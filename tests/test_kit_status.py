"""bin/kit-status: what is set up and what comes next. Invented data only."""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("kit_status", str(REPO / "bin/kit-status"))
spec = importlib.util.spec_from_loader("kit_status", loader)
ks = importlib.util.module_from_spec(spec)
loader.exec_module(ks)

FRESH = {"checkout": "/x/career-ops", "root": "/x/data", "doctor": {"missing": ["cv.md"], "unpersonalized": [], "plugins": []}}


def done(steps):
    return {step[0]: step[2] for step in steps}


class Assess(unittest.TestCase):
    def test_nothing_installed_points_at_step_one(self):
        quick, _ = ks.assess({"checkout": None, "root": None, "doctor": None})
        self.assertFalse(any(done(quick).values()))

    def test_fresh_install_needs_the_first_run_chat(self):
        quick, _ = ks.assess(FRESH)
        self.assertEqual(done(quick), {"install": True, "profile": False, "searches": False, "evaluate": False, "cv-pdf": False})

    def test_doctor_missing_files_keep_the_profile_open(self):
        facts = {**FRESH, "cv": True, "profile": True}
        self.assertFalse(done(ks.assess(facts)[0])["profile"])
        facts["doctor"] = {**FRESH["doctor"], "missing": []}
        self.assertTrue(done(ks.assess(facts)[0])["profile"])

    def test_unfilled_profile_sections_are_named(self):
        facts = {**FRESH, "doctor": {"missing": [], "unpersonalized": [{"path": "modes/_profile.md"}], "plugins": []}}
        depth = next(s for s in ks.assess(facts)[1] if s[0] == "profile-depth")
        self.assertFalse(depth[2])
        self.assertIn("modes/_profile.md", depth[3])

    def test_without_doctor_depth_is_not_claimed_done(self):
        depth = next(s for s in ks.assess({**FRESH, "doctor": None})[1] if s[0] == "profile-depth")
        self.assertFalse(depth[2])

    def test_enabled_plugins_count_disabled_do_not(self):
        off = {**FRESH, "doctor": {**FRESH["doctor"], "plugins": [{"id": "gmail", "enabled": False}]}}
        on = {**FRESH, "doctor": {**FRESH["doctor"], "plugins": [{"id": "job-alerts", "enabled": True}]}}
        self.assertFalse(done(ks.assess(off)[1])["alerts"])
        self.assertTrue(done(ks.assess(on)[1])["alerts"])
        self.assertTrue(done(ks.assess(on)[1])["plugins"])

    def test_schedule_by_timer_or_cron(self):
        for key in ("scan_timer", "cron_scan"):
            self.assertTrue(done(ks.assess({**FRESH, key: True})[1])["schedule"], key)
        self.assertFalse(done(ks.assess(FRESH)[1])["schedule"])

    def test_daily_reports_need_a_positive_count(self):
        for value, expected in (("0", False), ("10", True), ("x", False), (None, False)):
            self.assertEqual(done(ks.assess({**FRESH, "daily_evaluations": value})[1])["daily-reports"], expected, value)

    def test_every_step_names_an_existing_guide(self):
        quick, more = ks.assess(FRESH)
        for step in quick + more:
            self.assertTrue((REPO / "docs" / step[4]).is_file(), step[4])


class OnDisk(unittest.TestCase):
    """The file checks, on a throwaway career-ops folder and data folder."""

    def test_files_are_read_from_the_data_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout, root = Path(tmp) / "career-ops", Path(tmp) / "data"
            (checkout / "modes").mkdir(parents=True)
            (checkout / "modes/_custom.template.md").write_text("template\n")
            (checkout / "path-resolver.mjs").write_text("// what bin/career-ops-dir looks for\n")
            for sub in ("config", "reports", "output", "modes", "documents/cv"):
                (root / sub).mkdir(parents=True)
            (root / "cv.md").write_text("# CV\n" + "Invented line.\n" * 30)
            (root / "config/profile.yml").write_text("candidate: {}\n")
            (root / "portals.yml").write_text("tracked_companies: []\n")
            (root / "reports/001-acme-2026-01-01.md").write_text("report\n")
            (root / "documents/cv/old.md").write_text("old cv\n")
            (root / "modes/_custom.md").write_text("template\n")  # unchanged: no house rules yet
            env = {**os.environ, "CAREER_OPS_CHECKOUT": str(checkout), "CAREER_OPS_ROOT": str(root),
                   "JOB_HUNTING_SUITE_CONFIG": str(Path(tmp) / "none.yaml")}
            out = subprocess.run([sys.executable, str(REPO / "bin/kit-status"), "--json"],
                                 capture_output=True, text=True, env=env, timeout=120)
            self.assertEqual(out.returncode, 0, out.stderr)
            steps = {s["id"]: s["done"] for s in json.loads(out.stdout)["steps"]}
            self.assertTrue(steps["install"] and steps["searches"] and steps["evaluate"] and steps["documents"])
            self.assertFalse(steps["cv-pdf"])
            self.assertFalse(steps["house-rules"])
            self.assertFalse(steps["daily-reports"])


if __name__ == "__main__":
    unittest.main()
