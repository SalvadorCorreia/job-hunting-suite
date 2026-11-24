"""Bridge export on a synthetic vault (fictional data only)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SUITE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SUITE))

from bridge import export, policy, render  # noqa: E402
from bridge.vault import load_vault, parse_frontmatter  # noqa: E402

FIXTURE = SUITE / "tests" / "fixtures" / "vault"
CO = SUITE / "vendor" / "career-ops"


def settings(**over):
    s = dict(export.DEFAULTS)
    s.update(over)
    return s


class BridgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.vault = self.tmp / "vault"
        shutil.copytree(FIXTURE, self.vault)
        self.root = self.tmp / "root"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def build(self, consent=None, **over):
        outputs, decision, text = export.build(self.vault, settings(**over), consent or {"ask_approved": []})
        return outputs, decision, text

    def all_text(self, outputs):
        return "\n".join(outputs.values())

    def test_hide_never_exported_anywhere(self):
        outputs, decision, _ = self.build()
        text = self.all_text(outputs)
        self.assertNotIn("hidden-tool", text)
        self.assertNotIn("Hidden Tool", text)
        self.assertEqual(decision.withheld["Hidden Tool"], "cv_visibility: hide")

    def test_sentence_naming_withheld_note_is_dropped(self):
        outputs, _, text = self.build()
        self.assertIn("Mobile app that tracks habits. Works offline.", outputs["cv.md"])
        self.assertIn("Likes quiet teams. Enjoys mentoring.", outputs["modes/_profile.md"])
        self.assertNotIn("Maybe Demo", outputs["cv.md"])
        self.assertEqual(text.dropped["Visible App"], 1)

    def test_ask_needs_ok(self):
        outputs, decision, _ = self.build()
        self.assertNotIn("maybe-demo", outputs["cv.md"])
        self.assertNotIn("Secret Skill", outputs["cv.md"])
        self.assertEqual(sorted(decision.pending_ask), ["Maybe Demo", "Secret Skill"])
        outputs, decision, _ = self.build({"ask_approved": ["Maybe Demo", "Secret Skill"]})
        self.assertIn("### maybe-demo", outputs["cv.md"])
        self.assertIn("Secret Skill", outputs["cv.md"])
        self.assertIn("Mentioned Maybe Demo to the team.", outputs["cv.md"])
        self.assertEqual(decision.pending_ask, [])

    def test_unverified_left_out(self):
        outputs, decision, _ = self.build()
        self.assertNotIn("unchecked-import", self.all_text(outputs))
        self.assertEqual(decision.withheld["Unchecked Import"], "verified: false")

    def test_unverified_profile_keeps_contact_drops_text(self):
        p = self.vault / "Profile" / "Profile.md"
        p.write_text(p.read_text().replace("verified: true", "verified: false"))
        outputs, _, _ = self.build()
        self.assertIn("Alex Example", outputs["cv.md"])
        self.assertNotIn("## Professional Summary", outputs["cv.md"])
        self.assertNotIn("headline", outputs["config/profile.yml"])

    def test_templates_folder_ignored(self):
        titles = [n.title for n in load_vault(self.vault)]
        self.assertEqual(titles.count("Project"), 0)

    def test_leak_check_stops_export(self):
        with self.assertRaises(policy.LeakError):
            policy.assert_no_leak({"cv.md": "Built hidden-tool."}, {"Hidden Tool", "hidden-tool"})
        policy.assert_no_leak({"cv.md": "Built visible-app."}, {"Hidden Tool", "hidden-tool"})

    def test_cv_shape_matches_career_ops(self):
        cv = self.build()[0]["cv.md"]
        for line in ["## Experience", "### Initech — Springfield", "**Backend Intern**",
                     "Jun 2025 – Sep 2025", "## Projects", "## Education", "## Skills"]:
            self.assertIn(line, cv)
        self.assertLess(cv.index("Python"), cv.index("Rust"))  # daily before past

    def test_metrics_round_down_and_threshold(self):
        self.assertEqual(render.round_down(1234), "1,200+")
        self.assertEqual(render.round_down(57), "50+")
        self.assertEqual(render.round_down(7), "7")
        cv = self.build(stars_over=20)[0]["cv.md"]
        self.assertIn("1,200+ downloads, 50+ GitHub stars", cv)
        self.assertNotIn("5 GitHub stars", cv)

    def test_contributor_stars_belong_to_repo(self):
        note = type("N", (), {})()
        fields = {"role": "contributor", "stars": 84558, "merged_prs": 1}
        note.get = fields.get
        self.assertEqual(render.project_metrics(note, {"stars_over": 20}),
                         ["1 merged pull request", "repository has 84,000+ GitHub stars"])
        fields.update(role="author", merged_prs=None)
        self.assertEqual(render.project_metrics(note, {"stars_over": 20}), ["84,000+ GitHub stars"])

    def test_cv_template_built_from_base(self):
        out = render.render_cv_template("<!DOCTYPE html>\n<html><style>\n  a {}\n</style></html>", "  .x {}\n")
        self.assertTrue(out.startswith("<!DOCTYPE html>\n<!-- " + render.MARKER))
        self.assertIn("  a {}\n\n  .x {}\n</style>", out)
        with self.assertRaises(ValueError):
            render.render_cv_template("<html></html>", "")
        outputs = self.build()[0]
        self.assertIn("attr(href)", outputs["data/templates/cv-template.suite.html"])
        self.assertIn("template: \"suite\"", outputs["config/profile.yml"])

    def test_grades_setting(self):
        self.assertIn("Grade: 15/20", self.build()[0]["cv.md"])
        self.assertNotIn("15/20", self.build(show_grades=False)[0]["cv.md"])

    def test_education_description_not_exported(self):
        self.assertNotIn("Internal note", self.build()[0]["cv.md"])

    def test_profile_yml_fields(self):
        yml = self.build(cv_max_pages=1)[0]["config/profile.yml"]
        for line in ['full_name: "Alex Example"', '- "Backend Engineer"', 'city: "Springfield"',
                     'country: "Freedonia"', "max_pages: 1", 'output: "en"']:
            self.assertIn(line, yml)

    def test_privacy_level_slot(self):
        from bridge import privacy
        self.assertEqual(privacy.level().value("candidate.email", "a"), "a")
        with self.assertRaises(ValueError):
            privacy.level("placeholders")

    def test_cli_writes_and_guards_foreign_files(self):
        (self.root / "config").mkdir(parents=True)
        (self.root / "config" / "profile.yml").write_text("candidate: {}\n")
        args = ["--vault", str(self.vault), "--data-root", str(self.root)]
        with self.assertRaises(SystemExit):
            export.main(args)
        self.assertEqual(export.main(args + ["--force"]), 0)
        self.assertTrue((self.root / "config" / "profile.yml.bak").exists())
        self.assertEqual(export.main(args), 0)  # own files are replaced without --force
        manifest = json.loads((self.vault / ".job-hunting-suite" / "bridge-export.json").read_text())
        self.assertIn("Hidden Tool", manifest["withheld"])
        for rel in export.OUTPUTS:
            self.assertNotIn("Hidden Tool", (self.root / rel).read_text())

    def test_cli_consent(self):
        args = ["--vault", str(self.vault), "--data-root", str(self.root)]
        export.main(args + ["--approve", "Maybe Demo"])
        self.assertIn("maybe-demo", (self.root / "cv.md").read_text())
        export.main(args + ["--revoke", "Maybe Demo"])
        self.assertNotIn("maybe-demo", (self.root / "cv.md").read_text())
        with self.assertRaises(SystemExit):
            export.main(args + ["--approve", "Hidden Tool"])

    def test_wrapped_bullets_and_paragraphs_join(self):
        from bridge.render import unwrap
        self.assertEqual(unwrap("- one\n  two\n- three\n\npara\nnext"),
                         ["- one two", "- three", "", "para next"])
        p = self.vault / "Projects" / "Small Lib.md"
        p.write_text(p.read_text() + "\n## Highlights\n\n- Parses CSV\n  and TSV fast.\n")
        self.assertIn("- Parses CSV and TSV fast.", self.build()[0]["cv.md"])

    def test_frontmatter_parser(self):
        meta, body = parse_frontmatter("---\na: 1\nb: [x, y]\nc:\n  - \"[[L]]\"\nd:\n---\nbody\n")
        self.assertEqual(meta, {"a": "1", "b": ["x", "y"], "c": ["[[L]]"], "d": []})
        self.assertEqual(body, "body\n")


@unittest.skipUnless(shutil.which("node") and (CO / "validate-profile.mjs").exists()
                     and (CO / "node_modules").exists(), "career-ops not installed")
class ContractTest(unittest.TestCase):
    """career-ops itself accepts the exported files."""

    def test_validate_profile_accepts_export(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            vault = tmp / "vault"
            shutil.copytree(FIXTURE, vault)
            export.main(["--vault", str(vault), "--data-root", str(tmp / "root")])
            res = subprocess.run(["node", "validate-profile.mjs", "--profile",
                                  str(tmp / "root" / "config" / "profile.yml"), "--json"],
                                 cwd=CO, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            report = json.loads(res.stdout)
            self.assertFalse(report.get("errors"), report)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
