"""bin/install-schedule: the systemd units it writes, with systemctl and nix faked."""
import os, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "bin" / "install-schedule"
NIXOS = Path("/etc/NIXOS").exists()


class InstallScheduleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        tmp = Path(self.tmp.name)
        self.fakebin = tmp / "bin"
        self.fakebin.mkdir()
        self.calls = tmp / "systemctl.log"
        for name in ("systemctl", "nix"):
            fake = self.fakebin / name
            fake.write_text(f'#!/bin/sh\necho "$@" >> "{self.calls}"\n')
            fake.chmod(0o755)
        self.config = tmp / "config"
        self.units = self.config / "systemd" / "user"
        self.data = tmp / "data"

    def tearDown(self):
        self.tmp.cleanup()

    def install(self, *args, store_path=False):
        path = f"{self.fakebin}:{os.environ['PATH']}"
        if store_path:
            path = f"/nix/store/abc-playwright/bin:{path}"
        env = {**os.environ, "PATH": path, "XDG_CONFIG_HOME": str(self.config),
               "CAREER_OPS_ROOT": str(self.data)}
        done = subprocess.run(["bash", str(SCRIPT), *args], env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def unit(self, name):
        return (self.units / name).read_text()

    def test_default_installs_scan_mailbox_and_weekly_prune(self):
        self.install()
        scan = self.unit("career-ops-scan.service")
        self.assertIn("ExecStart=", scan)
        self.assertIn(f'Environment="CAREER_OPS_ROOT={self.data}"', scan)
        self.assertIn('Environment="CAREER_OPS_CHECKOUT=', scan, "the career-ops folder of install time")
        self.assertTrue((self.units / "career-ops-mailbox.timer").exists())
        prune = self.unit("career-ops-prune.service")
        for scope in ("--pipeline", "--tracker"):
            self.assertIn(
                "ExecStart=-" + str(ROOT / "bin/career-ops")
                + f" check-liveness.mjs {scope} --discard-expired --apply", prune)
        self.assertNotIn("close-stale", prune)
        self.assertIn("OnCalendar=Mon *-*-* 08:30:00", self.unit("career-ops-prune.timer"))
        self.assertIn("career-ops-prune.timer", self.calls.read_text())

    def test_close_stale_and_verify_are_opt_in(self):
        self.install("--close-stale", "--verify", "--prune", "07:15")
        self.assertIn("close-stale.mjs --confirm", self.unit("career-ops-prune.service"))
        self.assertIn("OnCalendar=Mon *-*-* 07:15:00", self.unit("career-ops-prune.timer"))
        self.assertIn("bin/career-ops scan.mjs --verify\n", self.unit("career-ops-scan.service"))

    def test_no_prune_and_no_mailbox_remove_earlier_timers(self):
        self.install()
        self.install("--no-prune", "--no-mailbox")
        self.assertFalse((self.units / "career-ops-prune.service").exists())
        self.assertFalse((self.units / "career-ops-mailbox.timer").exists())
        self.assertTrue((self.units / "career-ops-scan.timer").exists())

    @unittest.skipIf(NIXOS, "NixOS turns --nix on by default")
    def test_without_nix_commands_run_directly(self):
        self.install(store_path=True)
        scan = self.unit("career-ops-scan.service")
        self.assertNotIn("nix-dev", scan)
        self.assertIn("ExecStart=" + str(ROOT / "bin/career-ops") + " scan.mjs", scan)

    def test_nix_runs_every_job_in_the_dev_shell_without_store_paths(self):
        self.install("--nix", "--close-stale", store_path=True)
        wrap = str(ROOT / "bin/nix-dev") + " "
        for name in ("career-ops-scan.service", "career-ops-mailbox.service",
                     "career-ops-prune.service"):
            text = self.unit(name)
            execs = [l for l in text.splitlines() if l.startswith("ExecStart=")]
            self.assertTrue(execs, name)
            for line in execs:
                self.assertTrue(line.split("=", 1)[1].lstrip("-").startswith(wrap), line)
            self.assertNotIn("/nix/store/", text, name)
            self.assertIn(str(self.fakebin), text, name)

    def test_remove_drops_all_three(self):
        self.install()
        self.install("--remove")
        self.assertEqual(list(self.units.iterdir()), [])

    def test_bad_time_is_refused(self):
        env = {**os.environ, "XDG_CONFIG_HOME": str(self.config)}
        done = subprocess.run(["bash", str(SCRIPT), "--prune", "25:00"], env=env,
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 2)
        self.assertIn("not a time: 25:00", done.stderr)


if __name__ == "__main__":
    unittest.main()
