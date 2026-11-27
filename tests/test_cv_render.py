"""End to end: the CV template the bridge exports renders through career-ops' own
build-cv-html.mjs and generate-pdf.mjs into a PDF an ATS can read.

Needs career-ops installed (node_modules, Playwright's Chromium) and poppler
(pdftotext, pdfinfo, pdffonts); skipped otherwise. The payload is fictional.
"""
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
from bridge import export, render  # noqa: E402

CO = SUITE / "vendor" / "career-ops"
PAYLOAD = SUITE / "tests" / "fixtures" / "cv-payload.json"
LIGATURES = {chr(c) for c in range(0xFB00, 0xFB07)}
TOOLS = ("node", "pdftotext", "pdfinfo", "pdffonts")


def have_tools():
    return all(shutil.which(t) for t in TOOLS) and (CO / "node_modules" / "playwright").exists()


@unittest.skipUnless(have_tools(), "career-ops with Playwright, or poppler, not installed")
class AtsRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.pdf = {}
        for style in export.CV_STYLES:
            cls.pdf[style] = cls.render(style, style)
        # A long extra link makes the contact line wrap.
        payload = json.loads(PAYLOAD.read_text(encoding="utf-8"))
        url = "https://alex-example-portfolio.example.org/projects"
        payload["candidate"]["portfolio"] = {"url": url, "display": url}
        wrapped = cls.tmp / "wrapped.json"
        wrapped.write_text(json.dumps(payload), encoding="utf-8")
        cls.pdf["wrapped"] = cls.render("wrapped", "ats", wrapped)

    @classmethod
    def render(cls, name, style, payload=PAYLOAD):
        root = cls.tmp / name
        (root / "tpl").mkdir(parents=True)
        template = root / "tpl" / "cv-template.suite.html"
        base = (CO / "templates" / "cv-template.html").read_text(encoding="utf-8")
        template.write_text(render.render_cv_template(base, export.cv_template_css(style)), encoding="utf-8")
        html, pdf = root / "cv.html", root / "cv.pdf"
        env = dict(os.environ, CAREER_OPS_ROOT=str(root))
        for args in (["build-cv-html.mjs", str(payload), str(html), str(template)],
                     ["generate-pdf.mjs", str(html), str(pdf), "--format=a4", "--skip-fact-check"]):
            res = subprocess.run(["node", *args], cwd=CO, env=env, capture_output=True, text=True, timeout=180)
            if res.returncode != 0:
                raise AssertionError(f"{args[0]} failed for {style}: {res.stderr[-800:]}")
        return pdf

    def text(self, style):
        return subprocess.run(["pdftotext", "-enc", "UTF-8", str(self.pdf[style]), "-"],
                              capture_output=True, text=True, check=True).stdout

    def pages(self, style):
        info = subprocess.run(["pdfinfo", str(self.pdf[style])], capture_output=True, text=True, check=True).stdout
        return int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))

    def test_ats_style_fits_one_page(self):
        # The same content takes more than one page in career-ops' own look.
        self.assertEqual(self.pages("ats"), 1)

    def test_ats_style_is_denser_than_career_ops(self):
        self.assertLessEqual(self.pages("ats"), self.pages("career-ops"))

    def test_every_payload_fact_is_extractable(self):
        payload = json.loads(PAYLOAD.read_text(encoding="utf-8"))
        text = " ".join(self.text("ats").split())
        facts = [payload["candidate"]["name"], payload["candidate"]["email"]]
        facts += [b for job in payload["experience"] for b in job["bullets"]]
        facts += [p["description"] for p in payload["projects"]]
        facts += [s["items"] for s in payload["skills"]]
        for fact in facts:
            self.assertIn(" ".join(fact.split()), text)

    def test_no_ligature_characters(self):
        self.assertFalse(LIGATURES & set(self.text("ats")))

    def test_links_shown_as_full_addresses(self):
        text = self.text("ats")
        self.assertIn("https://github.com/example/scanner", text)
        self.assertIn("https://linkedin.com/in/example", text)

    def test_name_first_and_certification_line_clean(self):
        lines = [l.strip() for l in self.text("ats").splitlines() if l.strip()]
        self.assertEqual(lines[0], "Alex Example")
        self.assertIn("OSCP, OffSec, 2025", lines)
        self.assertIn("Best Student Project, Example University, 2025", lines)

    def test_wrapped_contact_line_has_no_dangling_separator(self):
        lines = [l.strip() for l in self.text("wrapped").splitlines() if l.strip()]
        contact = lines[1:3]
        self.assertIn("alex-example-portfolio", contact[1], "contact line did not wrap")
        self.assertIn("Freedonia", contact[1])
        for line in contact:
            self.assertFalse(line.startswith("|") or line.endswith("|"), line)

    def test_helvetica_metric_font_embedded(self):
        fonts = subprocess.run(["pdffonts", str(self.pdf["ats"])], capture_output=True, text=True, check=True).stdout
        self.assertIn("LiberationSans", fonts)


if __name__ == "__main__":
    unittest.main()
