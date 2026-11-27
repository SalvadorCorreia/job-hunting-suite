"""Bridge export on a synthetic vault (fictional data only)."""
import json
import os
import re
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


_SAVED_CONFIG = None


def setUpModule():
    # Never the owner's suite config: it may point at job-hunter, whose metrics
    # refresh goes to the network and writes notes.
    global _SAVED_CONFIG
    _SAVED_CONFIG = os.environ.get("JOB_HUNTING_SUITE_CONFIG")
    os.environ["JOB_HUNTING_SUITE_CONFIG"] = str(Path(tempfile.gettempdir()) / "no-such-suite-config.yaml")


def tearDownModule():
    if _SAVED_CONFIG is None:
        os.environ.pop("JOB_HUNTING_SUITE_CONFIG", None)
    else:
        os.environ["JOB_HUNTING_SUITE_CONFIG"] = _SAVED_CONFIG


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

    def test_obsidian_plugin_notes_ignored(self):
        """career-ops-plugin-obsidian writes untyped tracker notes into the vault (v0.1.0):
        they never become facts, and no export line comes from them."""
        folder = self.vault / "Career Ops" / "Applications"
        folder.mkdir(parents=True)
        (folder / "zenith-engineer.md").write_text(
            '---\ncompany: "Zenith"\nrole: "Engineer"\nstatus: "Applied"\nscore: 4.2\n'
            'source: "career-ops"\n---\n# Zenith — Engineer\n', encoding="utf-8")
        self.assertNotIn("zenith-engineer", [n.title for n in load_vault(self.vault)])
        self.assertNotIn("Zenith", self.all_text(self.build()[0]))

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
        self.assertIn("attr(href)", outputs[export.CV_TEMPLATE])
        self.assertIn("template: \"suite\"", outputs["config/profile.yml"])

    def test_cv_style(self):
        ats = self.build()[0][export.CV_TEMPLATE]
        self.assertIn("--page-margin: 1.4cm 1.6cm", ats)
        self.assertIn("attr(href)", ats)
        plain = self.build(cv_style="career-ops")[0][export.CV_TEMPLATE]
        self.assertNotIn("1.4cm 1.6cm", plain)
        self.assertIn("attr(href)", plain)
        self.assertEqual(export.settings_from({"bridge_cv_style": "career-ops"})["cv_style"], "career-ops")
        with self.assertRaises(ValueError):
            self.build(cv_style="fancy")

    def test_ats_css_appended_after_base_rules(self):
        # Later rules win at equal specificity: the suite CSS must follow every base rule.
        out = self.build()[0][export.CV_TEMPLATE]
        style = out.split("<style>", 1)[1].split("</style>", 1)[0]
        self.assertGreater(style.index("--page-margin: 1.4cm 1.6cm"), style.index("--page-margin: 0.6in"))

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

    def test_page_format_only_when_set(self):
        self.assertNotIn("page_format", self.build()[0]["config/profile.yml"])
        self.assertIn('page_format: "a4"', self.build(page_format="a4")[0]["config/profile.yml"])
        self.assertEqual(export.settings_from({"bridge_page_format": "a4"})["page_format"], "a4")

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

    def test_section_order(self):
        base = (CO / "templates" / "cv-template.html").read_text(encoding="utf-8")
        titles = lambda html: re.findall(r"\{\{SECTION_([A-Z]+)\}\}", html)
        self.assertEqual(render.reorder_sections(base, []), base)
        out = render.reorder_sections(base, render.parse_section_order(" Education , projects"))
        self.assertEqual(titles(out)[:2], ["EDUCATION", "PROJECTS"])
        rest = [t for t in titles(base) if t not in ("EDUCATION", "PROJECTS")]
        self.assertEqual(titles(out)[2:], rest)
        self.assertEqual(sorted(out), sorted(base))
        self.assertGreater(out.index("<!-- END -->"), out.index("{{SECTION_" + titles(out)[-1] + "}}"))
        for bad in ("educaton", "skills, skills"):
            with self.assertRaises(ValueError):
                render.parse_section_order(bad)
        with self.assertRaises(ValueError):
            render.reorder_sections(base.replace("<!-- END -->", ""), ["skills"])
        with self.assertRaises(ValueError):
            render.reorder_sections(base.replace("  <!-- PROJECTS -->\n", ""), ["skills"])
        exported = self.build(cv_section_order="education")[0][export.CV_TEMPLATE]
        self.assertEqual(titles(exported)[0], "EDUCATION")
        self.assertEqual(titles(self.build()[0][export.CV_TEMPLATE]), titles(base))

    def test_cv_template_is_a_pack_with_its_sections(self):
        outputs = self.build()[0]
        self.assertTrue(export.CV_TEMPLATE.startswith(export.CV_PACK + "/"))
        sections = {rel for rel in outputs if rel.startswith(export.CV_PACK + "/sections/")}
        base = {p.name for p in export.BASE_SECTIONS.glob("*.html")}
        self.assertTrue(base, "career-ops ships section partials")
        self.assertEqual(sections, {f"{export.CV_PACK}/sections/{n}" for n in base})
        for rel in sections:
            self.assertIn(render.MARKER, outputs[rel])
            self.assertIn("<!--ENTRY-->", outputs[rel])
        ats = outputs[f"{export.CV_PACK}/sections/projects.html"]
        self.assertIn('<ul class="project-points">', ats)
        self.assertIn('class="edu-where"', outputs[f"{export.CV_PACK}/sections/education.html"])
        self.assertIn('class="job-where"', outputs[f"{export.CV_PACK}/sections/experience.html"])
        plain = self.build(cv_style="career-ops")[0][f"{export.CV_PACK}/sections/projects.html"]
        self.assertNotIn("project-points", plain)
        self.assertIn((export.BASE_SECTIONS / "projects.html").read_text(encoding="utf-8"), plain)

    def test_cli_removes_only_its_own_legacy_template(self):
        args = ["--vault", str(self.vault), "--data-root", str(self.root), "--no-metrics"]
        legacy = self.root / export.LEGACY_CV_TEMPLATE
        legacy.parent.mkdir(parents=True)
        legacy.write_text(f"<!DOCTYPE html>\n<!-- {render.MARKER} -->\n")
        self.assertEqual(export.main(args), 0)
        self.assertFalse(legacy.exists())
        self.assertTrue((self.root / export.CV_TEMPLATE).exists())
        self.assertTrue((self.root / export.CV_PACK / "sections" / "projects.html").exists())
        legacy.write_text("<!DOCTYPE html>\n<!-- the user's own -->\n")
        self.assertEqual(export.main(args), 0)
        self.assertTrue(legacy.exists())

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

    # ── M2: CV text and agent notes, the rest of row 4 ──

    def career_profile(self, outputs):
        """The few fields the tests read, from the YAML the bridge writes."""
        return outputs["data/career-profile.yml"]

    def test_agent_notes_never_reach_cv(self):
        outputs = self.build()[0]
        self.assertNotIn("Dates confirmed by the owner", outputs["cv.md"])
        self.assertNotIn("Stars refreshed by the metrics script", outputs["cv.md"])
        self.assertNotIn("Internal note", outputs["cv.md"])
        yml = self.career_profile(outputs)
        self.assertIn('text: "Dates confirmed by the owner on 2025-10-01."', yml)
        self.assertIn('section: "Agent notes"', yml)
        self.assertIn('text: "Internal note: not for the CV."', yml)  # education Description is not CV text

    def test_agent_notes_kept_out_of_facts(self):
        yml = self.career_profile(self.build()[0])
        facts_part = yml.split("agent_notes:")[0]
        self.assertNotIn("Dates confirmed", facts_part)
        self.assertIn('text: "Cut billing job runtime from 40 to 12 minutes."', facts_part)

    def test_career_profile_shape(self):
        yml = self.career_profile(self.build()[0])
        self.assertTrue(yml.startswith("# " + render.MARKER))
        for line in ["schema_version: 1", "candidate: {}", "experiences:", "projects:", "education:",
                     "certifications:", "skills:", "facts: []"]:
            self.assertIn(line, yml)
        ids = re.findall(r'id: "([^"]+)"', yml)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertNotIn("needs_review", yml)
        self.assertRegex(yml, r'line: 21\n\s+quote: "- Cut billing job runtime')

    def test_career_profile_skips_items_naming_withheld_notes(self):
        outputs, decision, text = self.build()
        yml = self.career_profile(outputs)
        for name in ["Hidden Tool", "hidden-tool", "Maybe Demo", "maybe-demo", "Unchecked", "Secret Skill"]:
            self.assertNotIn(name, yml)
        self.assertNotIn("Same team that later built", yml)
        self.assertNotIn("habits", yml)  # its paragraph names Hidden Tool; the CV keeps the rest
        self.assertIn("Works offline.", outputs["cv.md"])
        self.assertEqual(text.dropped["Backend Intern at Initech"], 2)  # counted once across files

    def test_ask_note_joins_career_profile_after_ok(self):
        yml = self.career_profile(self.build({"ask_approved": ["Maybe Demo"]})[0])
        self.assertIn('label: "maybe-demo"', yml)

    def test_brief_says_nothing_about_unset_relocation(self):
        self.assertIn("Open to relocation: no.", self.build()[0]["modes/_brief.md"])
        prefs = self.vault / "Profile" / "Preferences.md"
        prefs.write_text(prefs.read_text(encoding="utf-8").replace("relocation: false\n", ""), encoding="utf-8")
        self.assertNotIn("relocation", self.build()[0]["modes/_brief.md"].lower())

    def test_brief_has_no_template_placeholders(self):
        brief = self.build()[0]["modes/_brief.md"]
        template = (CO / "modes" / "_brief.template.md").read_text(encoding="utf-8")
        for token in set(re.findall(r"\{[^{}\n]{2,60}\}", template)):
            self.assertNotIn(token, brief)
        for line in ["# Alex Example — Triage Brief", "## Target Archetypes", "- Backend Engineer",
                     "**Hard floor: 30,000 EUR gross per year.**", "- No gambling companies.",
                     "- visible-app: 1,200+ downloads, 50+ GitHub stars"]:
            self.assertIn(line, brief)

    def test_article_digest(self):
        digest = self.build()[0]["article-digest.md"]
        self.assertIn("## visible-app", digest)
        self.assertIn("**Hero metrics:** 1,200+ downloads, 50+ GitHub stars", digest)
        self.assertIn("- Mobile app that tracks habits. Works offline.", digest)
        self.assertNotIn("Hidden Tool", digest)

    def test_cv_facts(self):
        facts = json.loads(self.build()[0]["config/cv-facts.json"])
        self.assertEqual(facts["_generated_by"], render.MARKER)
        self.assertIn("1,200+ downloads", facts["allow_metrics"])
        self.assertEqual(facts["forbidden_phrases"], [])
        for key in ("allow_facts", "allow_swaps", "warn_phrases"):
            self.assertEqual(facts[key], [])
        outputs, _, _ = self.build(forbid_hidden_names=True)
        self.assertEqual(json.loads(outputs["config/cv-facts.json"])["forbidden_phrases"],
                         ["Hidden Tool", "hidden-tool"])

    def test_forbidden_names_pass_the_leak_check_only_when_asked(self):
        # Hidden names in cv-facts.json are what the owner opted into; nothing else may carry them.
        outputs, decision, _ = self.build(forbid_hidden_names=True)
        others = {k: v for k, v in outputs.items() if k != "config/cv-facts.json"}
        policy.assert_no_leak(others, decision.names_withheld)

    def test_check_passes_then_catches_missing_and_leaks(self):
        args = ["--vault", str(self.vault), "--data-root", str(self.root)]
        self.assertEqual(export.main(args + ["--check"]), 1)  # nothing exported yet
        self.assertEqual(export.main(args), 0)
        self.assertEqual(export.main(args + ["--check"]), 0)
        cv = self.root / "cv.md"
        cv.write_text(cv.read_text().replace("- Cut billing job runtime from 40 to 12 minutes.\n", ""))
        self.assertEqual(export.main(args + ["--check"]), 1)
        export.main(args)
        self.assertEqual(export.main(args + ["--check"]), 0)
        digest = self.root / "article-digest.md"
        digest.write_text(digest.read_text() + "\nAlso built hidden-tool.\n")
        self.assertEqual(export.main(args + ["--check"]), 1)
        outputs, decision, _ = self.build()
        missing, leaks = export.check(self.root, outputs, decision)
        self.assertEqual(list(leaks), ["article-digest.md"])
        self.assertEqual(missing, {})

    def test_check_after_vault_change(self):
        args = ["--vault", str(self.vault), "--data-root", str(self.root)]
        export.main(args)
        note = self.vault / "Projects" / "Small Lib.md"
        note.write_text(note.read_text().replace("A tiny parsing library.", "A tiny, fast parsing library."))
        self.assertEqual(export.main(args + ["--check"]), 1)

    # ── row 15: metrics freshness ──

    def fake_job_hunter(self):
        jh = self.tmp / "jh"
        (jh / "scripts").mkdir(parents=True)
        log = self.tmp / "metrics.log"
        (jh / "scripts" / "update-metrics.py").write_text(
            "import sys\nopen(%r, 'a').write(' '.join(sys.argv[1:]) + '\\n')\n" % str(log))
        config = self.tmp / "suite.yaml"
        config.write_text(f"job_hunter_dir: {jh}\nbridge_metrics_max_age_days: 3\n")
        return config, log

    def run_with_config(self, config, extra):
        old = os.environ["JOB_HUNTING_SUITE_CONFIG"]
        os.environ["JOB_HUNTING_SUITE_CONFIG"] = str(config)
        try:
            return export.main(["--vault", str(self.vault), "--data-root", str(self.root)] + extra)
        finally:
            os.environ["JOB_HUNTING_SUITE_CONFIG"] = old

    def test_metrics_refreshed_by_age_before_export(self):
        config, log = self.fake_job_hunter()
        self.assertEqual(self.run_with_config(config, []), 0)
        self.assertEqual(log.read_text().split(), ["--vault", str(self.vault), "--max-age", "3"])

    def test_refresh_metrics_forces_every_project(self):
        config, log = self.fake_job_hunter()
        self.run_with_config(config, ["--refresh-metrics"])
        self.assertEqual(log.read_text().split(), ["--vault", str(self.vault)])

    def test_plan_check_and_no_metrics_never_refresh(self):
        config, log = self.fake_job_hunter()
        self.run_with_config(config, ["--plan"])
        self.run_with_config(config, ["--no-metrics"])
        self.run_with_config(config, ["--check"])
        self.assertFalse(log.exists())

    def test_refresh_without_job_hunter(self):
        args = ["--vault", str(self.vault), "--data-root", str(self.root)]
        self.assertEqual(export.main(args), 0)  # no job_hunter_dir: export without refreshing
        with self.assertRaises(SystemExit):
            export.main(args + ["--refresh-metrics"])

    def test_failed_refresh_stops_export(self):
        config, _ = self.fake_job_hunter()
        script = self.tmp / "jh" / "scripts" / "update-metrics.py"
        script.write_text("import sys\nsys.exit('boom')\n")
        with self.assertRaises(SystemExit):
            self.run_with_config(config, [])
        self.assertFalse((self.root / "cv.md").exists())


@unittest.skipUnless(shutil.which("node") and (CO / "validate-profile.mjs").exists()
                     and (CO / "node_modules").exists(), "career-ops not installed")
class ContractTest(unittest.TestCase):
    """career-ops itself accepts the exported files."""

    def test_validate_profile_accepts_export(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            vault = tmp / "vault"
            shutil.copytree(FIXTURE, vault)
            config = tmp / "suite.yaml"
            config.write_text("bridge_page_format: a4\n", encoding="utf-8")
            os.environ["JOB_HUNTING_SUITE_CONFIG"] = str(config)
            try:
                export.main(["--vault", str(vault), "--data-root", str(tmp / "root")])
            finally:
                os.environ["JOB_HUNTING_SUITE_CONFIG"] = str(Path(tempfile.gettempdir()) / "no-such-suite-config.yaml")
            self.assertIn('page_format: "a4"', (tmp / "root" / "config" / "profile.yml").read_text(encoding="utf-8"))
            res = subprocess.run(["node", "validate-profile.mjs", "--profile",
                                  str(tmp / "root" / "config" / "profile.yml"), "--json"],
                                 cwd=CO, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            report = json.loads(res.stdout)
            self.assertFalse(report.get("errors"), report)
        finally:
            shutil.rmtree(tmp)

    def test_career_ops_reads_career_profile_and_cv_facts(self):
        """lib/career-profile.mjs validates the profile, and verify-cv-facts loads the gate config."""
        tmp = Path(tempfile.mkdtemp())
        try:
            vault = tmp / "vault"
            shutil.copytree(FIXTURE, vault)
            root = tmp / "root"
            export.main(["--vault", str(vault), "--data-root", str(root)])
            script = (
                "import { readFileSync } from 'node:fs';"
                "import { loadYaml } from './lib/yaml-document.mjs';"
                "import { validateProfile } from './lib/career-profile.mjs';"
                "import { loadFactConfig } from './verify-cv-facts.mjs';"
                "const profile = loadYaml(readFileSync(process.argv[1], 'utf8'));"
                "const errors = validateProfile(profile);"
                "const facts = loadFactConfig(process.argv[2]);"
                "const notes = profile.experiences.flatMap(e => e.agent_notes || []).length;"
                "console.log(JSON.stringify({ errors, missing: facts.missing, notes }));"
            )
            res = subprocess.run(["node", "--input-type=module", "-e", script,
                                  str(root / "data" / "career-profile.yml"), str(root / "config" / "cv-facts.json")],
                                 cwd=CO, capture_output=True, text=True, timeout=120)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            out = json.loads(res.stdout.strip().splitlines()[-1])
            self.assertEqual(out["errors"], [])
            self.assertFalse(out["missing"])
            self.assertEqual(out["notes"], 1)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
