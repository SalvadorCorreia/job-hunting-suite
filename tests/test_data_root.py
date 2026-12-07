"""bin/data-root and bin/career-ops-dir: where the kit finds your data and career-ops."""
import os, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "bin" / "data-root"


CHECKOUT_DIR = ROOT / "bin" / "career-ops-dir"
RESOLVER = ROOT / "vendor" / "career-ops" / "path-resolver.mjs"


def run(env_root, config="", script=SCRIPT, **extra):
    with tempfile.TemporaryDirectory() as cfg:
        path = Path(cfg) / "config.yaml"
        if config:
            path.write_text(config)
        env = {**os.environ, "JOB_HUNTING_SUITE_CONFIG": str(path)}
        for name in ("CAREER_OPS_ROOT", "CAREER_OPS_DATA_DIR", "CAREER_OPS_CHECKOUT"):
            env.pop(name, None)
        if env_root is not None:
            env["CAREER_OPS_ROOT"] = str(env_root)
        env.update(extra)
        return subprocess.run(["bash", str(script)], env=env, capture_output=True, text=True)


def fake_checkout(parent):
    """A folder career-ops' own path-resolver.mjs runs from, as in a user's install."""
    co = Path(parent) / "career-ops"
    co.mkdir(parents=True)
    (co / "path-resolver.mjs").write_text(RESOLVER.read_text())
    return co


class DataRootTest(unittest.TestCase):
    def test_outside_the_repo_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            done = run(Path(tmp) / "data")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), str(Path(tmp) / "data"))

    def test_ignored_career_data_inside_the_repo_is_allowed(self):
        target = ROOT / "career-data"
        existed = target.exists()
        done = run(target)
        try:
            self.assertEqual(done.returncode, 0, done.stderr)
        finally:
            if not existed and target.exists():
                target.rmdir()

    def test_no_setting_defaults_to_career_data(self):
        target = ROOT / "career-data"
        existed = target.exists()
        done = run(None)
        try:
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), str(target))
        finally:
            if not existed and target.exists():
                target.rmdir()

    def test_a_tracked_folder_inside_the_repo_is_refused(self):
        done = run(ROOT / "docs" / "data-root-test")
        self.assertEqual(done.returncode, 1)
        self.assertIn("not ignored by git", done.stderr)
        self.assertFalse((ROOT / "docs" / "data-root-test").exists())


    def test_data_dir_is_an_alias_for_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            done = run(None, CAREER_OPS_DATA_DIR=str(Path(tmp) / "data"))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), str(Path(tmp) / "data"))

    def test_config_data_root_wins_over_the_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            co = fake_checkout(tmp)
            done = run(None, config=f"career_ops: {co}\ndata_root: {tmp}/mine\n")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), f"{tmp}/mine")

    @unittest.skipUnless(RESOLVER.exists(), "vendor/career-ops is not checked out")
    def test_own_checkout_uses_what_career_ops_uses(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = os.path.realpath(tmp)
            co = fake_checkout(tmp)
            done = run(None, config=f"career_ops: {co}\n")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), str(co), "no marker: the checkout holds the data, as in career-ops")
            (co / ".career-ops-data").write_text(f"{tmp}/elsewhere\n")
            done = run(None, config=f"career_ops: {co}\n")
            self.assertEqual(done.stdout.strip(), f"{tmp}/elsewhere", "the marker career-ops reads")
            branch = fake_checkout(Path(tmp) / "pr")
            done = run(None, config=f"career_ops: {co}\n", CAREER_OPS_CHECKOUT=str(branch))
            self.assertEqual(done.stdout.strip(), f"{tmp}/elsewhere", "a checkout tried for one run keeps your data")


class CheckoutTest(unittest.TestCase):
    def test_env_then_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = os.path.realpath(tmp)
            co = fake_checkout(tmp)
            done = run(None, config=f"career_ops: {co}\n", script=CHECKOUT_DIR)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), str(co))
            other = Path(tmp) / "other"
            other.mkdir()
            (other / "path-resolver.mjs").write_text("")
            done = run(None, config=f"career_ops: {co}\n", script=CHECKOUT_DIR, CAREER_OPS_CHECKOUT=str(other))
            self.assertEqual(done.stdout.strip(), str(other))

    def test_a_folder_that_is_not_career_ops_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            done = run(None, config=f"career_ops: {tmp}\n", script=CHECKOUT_DIR)
            self.assertEqual(done.returncode, 1)
            self.assertIn("No career-ops checkout found", done.stderr)


if __name__ == "__main__":
    unittest.main()
