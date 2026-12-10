import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PackageMetadataTests(unittest.TestCase):
    def test_console_entry_point(self):
        metadata = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertRegex(metadata, r'termux-backup\s*=\s*"termux_backup\.cli:main"')

    def test_engine_package_data_configured_for_wheel_and_sdist(self):
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
        self.assertIn('termux_backup = ["engines/*.sh"]', pyproject)
        self.assertRegex(manifest, r"recursive-include\s+src/termux_backup/engines\s+\*\.sh")

    def test_original_engine_sources_exist_in_repository(self):
        self.assertTrue((ROOT / "Sep-Termux-Backup-v2.sh").is_file())
        self.assertTrue((ROOT / "Sep-Termux-Restore-v2.sh").is_file())


if __name__ == "__main__":
    unittest.main()
