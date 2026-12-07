"""bin/nix-dev: enters the flake from vendor/career-ops, runs the command at the suite root."""
import os, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "bin" / "nix-dev"


class NixDevTest(unittest.TestCase):
    def test_drops_ld_library_path_and_targets_the_flake(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "nix.log"
            fake = Path(tmp) / "nix"
            fake.write_text(
                f'#!/bin/sh\n{{ echo "cwd=$PWD"; echo "ld=${{LD_LIBRARY_PATH-unset}}"; '
                f'printf "%s\\n" "$@"; }} > "{out}"\n')
            fake.chmod(0o755)
            env = {**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}",
                   "LD_LIBRARY_PATH": "/nix/store/other-alsa-lib/lib",
                   # No kit config, so bin/career-ops-dir falls back to the submodule.
                   "JOB_HUNTING_SUITE_CONFIG": str(Path(tmp) / "none.yaml")}
            env.pop("CAREER_OPS_CHECKOUT", None)
            done = subprocess.run(["bash", str(SCRIPT), "bin/career-ops", "doctor.mjs"],
                                  env=env, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            lines = out.read_text().splitlines()
            self.assertIn(f"cwd={ROOT / 'vendor/career-ops'}", lines)
            self.assertIn("ld=unset", lines)
            self.assertIn(str(ROOT / "vendor/career-ops"), lines)
            self.assertEqual(lines[-3:], [str(ROOT), "bin/career-ops", "doctor.mjs"])


if __name__ == "__main__":
    unittest.main()
