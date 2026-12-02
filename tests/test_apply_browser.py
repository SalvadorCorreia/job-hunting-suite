"""bin/apply end to end against local pages: fill, send, confirm, record in a
throwaway career-ops data root through the real set-status.mjs. Invented person.

Needs Playwright, Chrome and node, so it skips without them:
  ~/.local/share/job-hunting-suite/venv/bin/python -m unittest tests.test_apply_browser
"""
import http.server
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

from urllib.parse import urlparse

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from applylib import read_tracker  # noqa: E402

HEADER = """# Applications Tracker

| # | Date | Company | Role | Score | Status | PDF | Report | Notes | URL |
|---|------|---------|------|-------|--------|-----|--------|-------|-----|
"""

FORM = """<!doctype html><title>Job</title><form action="/{action}" method="post" enctype="multipart/form-data">
<label for=a>First Name *</label><input id=a name=first required>
<label for=b>Last Name *</label><input id=b name=last required>
<label for=c>Email *</label><input id=c name=mail type=email required>
<label for=d>CV *</label><input id=d name=cv type=file required>
<label><input type=checkbox name=ok required> I accept the privacy policy</label>
<label><input type=checkbox name=news> Send me the newsletter</label>{extra}
<button type=submit>Submit application</button></form>"""
PAGES = {
    "/good": FORM.format(action="thanks", extra=""),
    "/refused": FORM.format(action="refused", extra=""),
    "/unanswered": FORM.format(action="thanks", extra="<label for=e>Current role *</label><input id=e name=role required>"),
    "/captcha": FORM.format(action="thanks", extra='<iframe src="https://newassets.hcaptcha.com/x" width=300 height=80></iframe>'),
    "/login": '<form><label>Email</label><input type=email name=e><label>Password</label><input type=password name=p></form>',
    "/outside": "<button>Apply now</button>" + FORM.format(action="thanks", extra=""),
    "/ended": "<h1>This job is no longer available</h1>",
    # A select widget with a hidden required stand-in, as Greenhouse renders it.
    "/standin": FORM.format(action="thanks", extra='<label for=f>Country *</label><input id=f name=country role=combobox>'
                            '<input required tabindex=-1 aria-hidden=true style="opacity:0" name=standin>'),
    "/steps": FORM.format(action="step2", extra=""),
}
# A second step with as many fields as the first, under other names.
STEP2 = FORM.format(action="thanks", extra="").replace("name=first", "name=first2").replace("name=last", "name=last2") \
    .replace("name=mail", "name=mail2").replace("name=cv", "name=cv2").replace("name=ok", "name=ok2").replace("name=news", "name=news2")
SEEN = []


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, html, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(html.encode())

    def do_GET(self):
        path = urlparse(self.path).path
        self._send(PAGES.get(path, "nope"), 200 if path in PAGES else 404)

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        SEEN.append(body)
        if self.path == "/thanks":
            self._send("<h1>Thank you for your application</h1>")
        elif self.path == "/step2":
            self._send(STEP2)
        else:
            self._send(PAGES["/refused"])

    def log_message(self, *_):
        pass


@unittest.skipUnless((shutil.which("google-chrome-stable") or shutil.which("google-chrome")) and shutil.which("node"),
                     "needs Chrome and node")
class BrowserTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import playwright  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("needs Playwright")
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name) / "data-root"
        (cls.root / "data").mkdir(parents=True)
        (cls.root / "output").mkdir()
        (cls.root / "output/cv-ada.pdf").write_bytes(b"%PDF-1.4 invented")
        (cls.root / "data/application-answers.md").write_text(
            "---\ntype: answers\nfirst_name: Ada\nlast_name: Silva\nemail: ada@example.com\n---\n", encoding="utf-8")
        cls.config = Path(cls.tmp.name) / "config.yaml"
        cls.config.write_text("auto_apply: true\n", encoding="utf-8")
        cls.rows = []

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.tmp.cleanup()

    def run_fill(self, page, *flags, pdf="output/cv-ada.pdf", config=None):
        """Add an Evaluated row for the page, run bin/apply on it, return (outcome, status, notes)."""
        number = len(self.rows) + 1
        url = f"http://127.0.0.1:{self.server.server_address[1]}{page}"
        self.rows.append(f"| {number} | 2026-12-01 | Acme{number} | Role {page.strip('/')} | 4.0/5 | Evaluated | {pdf} | — | — | {url} |")
        (self.root / "data/applications.md").write_text(HEADER + "\n".join(self.rows) + "\n", encoding="utf-8")
        env = {**os.environ, "JOB_HUNTING_SUITE_APPLY_TEST": "1", "CAREER_OPS_ROOT": str(self.root),
               "JOB_HUNTING_SUITE_CONFIG": str(config or self.config),
               "JOB_HUNTING_SUITE_APPLY_PROFILE": str(Path(self.tmp.name) / "profile")}
        out = subprocess.run([sys.executable, str(REPO / "bin/apply"), *flags, str(number)],
                             capture_output=True, text=True, env=env, timeout=120)
        row = read_tracker(self.root)[number]
        self.rows[-1] = "| " + " | ".join(row.values()) + " |"
        return (out.stdout.split() or [out.stderr.strip()])[0], row["status"], row["notes"]

    def test_submits_records_and_keeps_newsletter_off(self):
        SEEN.clear()
        outcome, status, notes = self.run_fill("/good", "--submit")
        self.assertEqual((outcome, status), ("applied", "Applied"))
        self.assertIn("sent by bin/apply", notes)
        sent = SEEN[-1]
        self.assertIn(b"ada@example.com", sent)
        self.assertIn(b"invented", sent)
        self.assertNotIn(b'name="news"', sent)

    def test_sending_is_off_without_the_opt_in(self):
        SEEN.clear()
        off = Path(self.tmp.name) / "off.yaml"
        off.write_text("data_root: x\n", encoding="utf-8")
        outcome, status, _ = self.run_fill("/good", "--submit", config=off)
        self.assertTrue(outcome.startswith("Sending is off."), outcome)
        self.assertEqual((status, SEEN), ("Evaluated", []))

    def test_no_cv_sends_nothing(self):
        SEEN.clear()
        outcome, status, _ = self.run_fill("/good", "--submit", pdf="❌")
        self.assertEqual((outcome, status, SEEN), ("no_cv", "Evaluated", []))

    def test_only_evaluated_rows(self):
        self.run_fill("/good", "--submit")
        number = len(self.rows)
        env = {**os.environ, "JOB_HUNTING_SUITE_APPLY_TEST": "1", "CAREER_OPS_ROOT": str(self.root),
               "JOB_HUNTING_SUITE_CONFIG": str(self.config), "JOB_HUNTING_SUITE_APPLY_PROFILE": str(Path(self.tmp.name) / "profile")}
        SEEN.clear()
        out = subprocess.run([sys.executable, str(REPO / "bin/apply"), "--submit", str(number)],
                             capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual((out.stdout.split()[0], SEEN), ("skipped", []))

    def test_uses_the_forms_own_button_not_another_apply_button(self):
        self.assertEqual(self.run_fill("/outside", "--submit")[:2], ("applied", "Applied"))

    def test_without_submit_nothing_is_sent(self):
        SEEN.clear()
        outcome, status, _ = self.run_fill("/good")
        self.assertEqual((outcome, status, SEEN), ("filled", "Evaluated", []))

    def test_no_confirmation_is_unclear_and_not_recorded(self):
        self.assertEqual(self.run_fill("/refused", "--submit")[:2], ("unclear", "Evaluated"))

    def test_unanswered_required_sends_nothing(self):
        SEEN.clear()
        outcome, status, _ = self.run_fill("/unanswered", "--submit")
        self.assertEqual((outcome, status, SEEN), ("needs_answer", "Evaluated", []))

    def test_captcha_stops_before_sending(self):
        SEEN.clear()
        outcome, status, _ = self.run_fill("/captcha", "--submit")
        self.assertEqual((outcome, status, SEEN), ("captcha", "Evaluated", []))

    def test_login_page_gets_nothing(self):
        self.assertEqual(self.run_fill("/login", "--submit")[0], "login")

    def test_next_step_with_as_many_fields_is_filled_and_sent(self):
        SEEN.clear()
        self.assertEqual(self.run_fill("/steps", "--submit")[:2], ("applied", "Applied"))
        self.assertEqual(len(SEEN), 2)
        self.assertIn(b'name="first2"', SEEN[-1])

    def test_hidden_stand_in_is_not_a_field(self):
        report = Path(self.tmp.name) / "standin.json"
        self.run_fill("/standin", "--scan", "--report", str(report))
        result = __import__("json").loads(report.read_text())[0]
        self.assertEqual(result["outcome"], "scanned")
        self.assertTrue(result["detail"].startswith("7 fields"), result["detail"])  # 6 + the widget

    def test_ended_job(self):
        self.assertEqual(self.run_fill("/ended", "--submit")[0], "dead")


if __name__ == "__main__":
    unittest.main()
