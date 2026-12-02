"""bin/data-root: the data root may sit inside the suite only where git ignores it."""
import os, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "bin" / "data-root"


def run(env_root):
    with tempfile.TemporaryDirectory() as cfg:
        env = {**os.environ, "JOB_HUNTING_SUITE_CONFIG": str(Path(cfg) / "none.yaml")}
        env.pop("CAREER_OPS_ROOT", None)
        if env_root is not None:
            env["CAREER_OPS_ROOT"] = str(env_root)
        return subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True)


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


if __name__ == "__main__":
    unittest.main()
