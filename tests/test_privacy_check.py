"""Tests for scripts/privacy-check.py, run in throwaway git repos."""
import os, shutil, subprocess, sys, tempfile, unittest

FAKE = "someone" + "@" + "realmail.pt"  # built at runtime so the check does not flag this file
SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "privacy-check.py")

class PrivacyCheck(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.terms = os.path.join(self.dir, "terms")
        self.repo = os.path.join(self.dir, "repo")
        os.mkdir(self.repo)
        subprocess.run(["git", "init", "-q", self.repo], check=True)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def run_check(self, files, terms=None, staged=False, public=None):
        for name, text in files.items():
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        env = dict(os.environ, SUITE_PRIVATE_TERMS=self.terms,
                   SUITE_PUBLIC_STRINGS=os.path.join(self.dir, "public"))
        if public is not None:
            with open(env["SUITE_PUBLIC_STRINGS"], "w") as f:
                f.write("\n".join(public))
        if terms is not None:
            with open(self.terms, "w") as f:
                f.write("\n".join(terms))
        args = [sys.executable, os.path.abspath(SCRIPT)] + (["--staged"] if staged else [])
        return subprocess.run(args, cwd=self.repo, env=env, capture_output=True, text=True)

    def test_public_string_hides_only_its_own_match(self):
        files = {"a.md": "clone github.com/JaneDoe/tool\n", "b.md": "written by JaneDoe\n"}
        r = self.run_check(files, terms=["Doe"], public=["github.com/JaneDoe/"])
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("a.md", r.stdout)
        self.assertIn("b.md:1: private term", r.stdout)

    def test_clean_repo_passes(self):
        r = self.run_check({"a.md": "nothing personal, see user@example.com"})
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_email_fails(self):
        r = self.run_check({"a.md": "mail me at " + FAKE})
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.md:1: email", r.stdout)

    def test_secret_fails(self):
        r = self.run_check({"a.py": "key = 'sk-" + "a" * 30 + "'"})
        self.assertIn("secret", r.stdout)

    def test_private_term_fails_without_printing_it(self):
        r = self.run_check({"a.md": "made by Zorblax"}, terms=["zorblax"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("private term", r.stdout)
        self.assertNotIn("zorblax", r.stdout.lower())

    def test_staged_only_checks_added_lines(self):
        self.run_check({"a.md": "old line\n"})
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "commit", "-qm", "x", "--no-verify"], check=True)
        r = self.run_check({"a.md": "old line\nnew " + FAKE + "\n"}, staged=True)
        self.assertIn("a.md:2: email", r.stdout)
        self.assertEqual(r.returncode, 1)

    def test_vendor_is_skipped(self):
        r = self.run_check({"vendor/x/a.md": FAKE})
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_allow_marker(self):
        r = self.run_check({"a.md": "+351 912 345 678 privacy-check: allow"})
        self.assertEqual(r.returncode, 0, r.stdout)

if __name__ == "__main__":
    unittest.main()
