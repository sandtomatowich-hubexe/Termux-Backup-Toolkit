"""Run the real Bash engines against a throw-away fake Termux. Nothing outside a temp folder is touched."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ENGINES = Path(__file__).resolve().parents[1] / "src/termux_backup/engines"
NEEDED = ("bash", "tar", "gzip", "sha256sum", "numfmt", "du", "xargs", "awk")


@unittest.skipUnless(all(shutil.which(c) for c in NEEDED), "needs GNU tools")
class SandboxTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.prefix = self.root / "prefix"
        self.sdcard = self.root / "sdcard"
        self.stubs = self.root / "stubs"
        for d in (self.home / "storage", self.prefix, self.sdcard, self.stubs):
            d.mkdir(parents=True)
        (self.home / "storage/shared").symlink_to(self.sdcard)
        (self.home / "notes.txt").write_text("version one")
        (self.prefix / "tool").write_text("x")
        for name, body in {
            "pkg": 'if [ "$1" = list-installed ]; then echo "bash/stable 5.2 arm [installed]"; echo "ghost-pkg/stable 1 arm [installed]"; fi\necho "$@" >> "$STUB_LOG"',
            "dpkg-query": 'printf "bash\\t5.2\\n"',
            "getprop": "true",
            "apt-cache": '[ "$2" != ghost-pkg ]',
        }.items():
            stub = self.stubs / name
            stub.write_text("#!/bin/sh\n" + body + "\n")
            stub.chmod(0o755)
        self.backup_dir = self.sdcard / "Termux-Backup"

    def run_engine(self, name, *args, home=None, stdin="", extra_path=None):
        env = dict(os.environ, HOME=str(home or self.home), PREFIX=str(self.prefix), TERM="dumb",
                   STUB_LOG=str(self.root / "stub.log"),
                   PATH=f"{extra_path + ':' if extra_path else ''}{self.stubs}:{os.environ['PATH']}")
        return subprocess.run(["bash", str(ENGINES / name), *args], input=stdin, text=True,
                              capture_output=True, env=env, timeout=120)

    def backup(self, **kw):
        return self.run_engine("Sep-Termux-Backup-v2.sh", **kw)

    def test_backup_is_complete_and_verifiable(self):
        result = self.backup()
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("termux-home.tar.gz", "termux-prefix.tar.gz", "SHA256SUMS.txt", "BACKUP-MANIFEST.txt"):
            self.assertTrue((self.backup_dir / name).is_file(), name)
        check = subprocess.run(["sha256sum", "-c", "SHA256SUMS.txt"], cwd=self.backup_dir, capture_output=True)
        self.assertEqual(check.returncode, 0)
        self.assertFalse((self.sdcard / "Termux-Backup-incomplete").exists())

    def test_second_backup_updates_and_keeps_previous(self):
        self.assertEqual(self.backup().returncode, 0)
        (self.home / "notes.txt").write_text("version two")
        self.assertEqual(self.backup().returncode, 0)

        def notes(folder):
            out = subprocess.run(["tar", "-xzOf", str(folder / "termux-home.tar.gz"), "./notes.txt"],
                                 capture_output=True, text=True)
            return out.stdout
        self.assertEqual(notes(self.backup_dir), "version two")
        self.assertEqual(notes(self.sdcard / "Termux-Backup-previous"), "version one")

    def test_failed_backup_keeps_last_good_backup(self):
        self.assertEqual(self.backup().returncode, 0)
        before = (self.backup_dir / "SHA256SUMS.txt").read_text()
        broken = self.root / "broken"
        broken.mkdir()
        (broken / "tar").write_text("#!/bin/sh\nexit 2\n")
        (broken / "tar").chmod(0o755)
        result = self.backup(extra_path=str(broken))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.backup_dir / "SHA256SUMS.txt").read_text(), before)
        self.assertFalse((self.sdcard / "Termux-Backup-incomplete").exists())

    def test_backup_refuses_without_shared_storage(self):
        (self.home / "storage/shared").unlink()
        result = self.backup()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("termux-setup-storage", result.stdout + result.stderr)
        self.assertFalse((self.home / "storage/shared").exists())

    def test_restore_recreates_home_files(self):
        self.assertEqual(self.backup().returncode, 0)
        fresh = self.root / "fresh-home"
        fresh.mkdir()
        result = self.run_engine("Sep-Termux-Restore-v2.sh", str(self.backup_dir), home=fresh, stdin="RESTORE\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((fresh / "notes.txt").read_text(), "version one")
        self.assertIn("install -y bash", (self.root / "stub.log").read_text())
        self.assertIn("ghost-pkg", result.stdout)
        self.assertNotIn("install -y ghost-pkg", (self.root / "stub.log").read_text())

    def fake_tar(self, errors):
        """A tar that extracts for real, then reports the given errors and exits 2."""
        folder = self.root / "faketar"
        folder.mkdir()
        real = shutil.which("tar")
        (folder / "tar").write_text(
            f'#!/bin/bash\n{real} "$@" 2>/dev/null\nrc=$?\ncase " $* " in *" -x"*) printf "{errors}" >&2; exit 2;; esac\nexit $rc\n')
        (folder / "tar").chmod(0o755)
        return str(folder)

    def restore_fresh(self, **kw):
        fresh = self.root / "fresh-home"
        fresh.mkdir()
        result = self.run_engine("Sep-Termux-Restore-v2.sh", str(self.backup_dir), home=fresh,
                                 stdin="RESTORE\n", **kw)
        return fresh, result

    def test_restore_tolerates_timestamp_warnings(self):
        self.assertEqual(self.backup().returncode, 0)
        path = self.fake_tar("tar: ./a: Cannot utime: Permission denied\\ntar: Exiting with failure status due to previous errors\\n")
        fresh, result = self.restore_fresh(extra_path=path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((fresh / "notes.txt").read_text(), "version one")
        self.assertIn("read-only files", result.stdout)

    def test_restore_still_fails_on_real_tar_errors(self):
        self.assertEqual(self.backup().returncode, 0)
        path = self.fake_tar("tar: ./b: Cannot open: Permission denied\\ntar: Exiting with failure status due to previous errors\\n")
        _, result = self.restore_fresh(extra_path=path)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HOME restore failed", result.stdout + result.stderr)

    def test_restore_requires_confirmation_and_valid_backup(self):
        self.assertEqual(self.backup().returncode, 0)
        fresh = self.root / "fresh-home"
        fresh.mkdir()
        declined = self.run_engine("Sep-Termux-Restore-v2.sh", str(self.backup_dir), home=fresh, stdin="no\n")
        self.assertNotEqual(declined.returncode, 0)
        self.assertEqual(list(fresh.iterdir()), [])
        (self.backup_dir / "termux-home.tar.gz").unlink()
        missing = self.run_engine("Sep-Termux-Restore-v2.sh", str(self.backup_dir), home=fresh, stdin="RESTORE\n")
        self.assertNotEqual(missing.returncode, 0)

    def test_restore_rejects_corrupted_archive(self):
        self.assertEqual(self.backup().returncode, 0)
        with open(self.backup_dir / "termux-home.tar.gz", "ab") as f:
            f.write(b"corrupt")
        fresh = self.root / "fresh-home"
        fresh.mkdir()
        result = self.run_engine("Sep-Termux-Restore-v2.sh", str(self.backup_dir), home=fresh, stdin="RESTORE\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(fresh.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
