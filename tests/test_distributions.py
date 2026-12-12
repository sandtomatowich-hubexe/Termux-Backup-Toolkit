import os
import subprocess
import sys
import tarfile
import tempfile
import shutil
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINES = ("Sep-Termux-Backup-v2.sh", "Sep-Termux-Restore-v2.sh")


class DistributionTests(unittest.TestCase):
    def test_bundled_engines_are_identical(self):
        for name in ENGINES:
            bundled = ROOT / "src/termux_backup/engines" / name
            self.assertEqual(bundled.read_bytes(), (ROOT / name).read_bytes())

    def test_wheel_and_sdist_contain_engines(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns(".git", "build", "dist", "*.egg-info"))
            out = Path(tmp) / "out"
            code = ("import sys; from setuptools import build_meta as b; out = sys.argv[1]; "
                    "b.build_sdist(out); b.build_wheel(out)")
            subprocess.run([sys.executable, "-c", code, str(out)], cwd=source,
                           check=True, capture_output=True)
            with zipfile.ZipFile(next(out.glob("*.whl"))) as wheel:
                for name in ENGINES:
                    self.assertEqual(wheel.read(f"termux_backup/engines/{name}"), (ROOT / name).read_bytes())
            with tarfile.open(next(out.glob("*.tar.gz"))) as sdist:
                names = sdist.getnames()
                for name in ENGINES:
                    self.assertTrue(any(n.endswith(f"/src/termux_backup/engines/{name}") for n in names))


if __name__ == "__main__":
    unittest.main()
