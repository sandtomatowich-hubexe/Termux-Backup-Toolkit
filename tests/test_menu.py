import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from termux_backup.dispatcher import EngineDispatcher
from termux_backup.menu import run_menu


class Terminal(io.StringIO):
    def isatty(self):
        return True


def drive(inputs, valid=True, **kwargs):
    """Run the menu on a fake terminal; return (status, dispatcher, output)."""
    dispatcher = mock.Mock(spec=EngineDispatcher)
    dispatcher.run.return_value = 0
    out = Terminal()
    checks = (mock.patch("termux_backup.runtime.validate_runtime", return_value=None)
              if valid else mock.patch.dict("os.environ", {"PREFIX": "/usr"}))
    with mock.patch("sys.stdin", Terminal()), contextlib.redirect_stdout(out), \
         contextlib.redirect_stderr(io.StringIO()), \
         mock.patch("builtins.input", side_effect=inputs), checks:
        status = run_menu(dispatcher, **kwargs)
    return status, dispatcher, out.getvalue()


class MenuTests(unittest.TestCase):
    def test_invalid_choice_then_exit(self):
        status, dispatcher, out = drive(["abc", "0"])
        self.assertEqual(status, 0)
        self.assertIn("Invalid selection", out)
        dispatcher.run.assert_not_called()

    def test_backup_selection_dispatches_engine(self):
        status, dispatcher, _ = drive(["1", "0"])
        self.assertEqual(status, 0)
        dispatcher.run.assert_called_once_with("backup", [])

    def test_demo_selection_dispatches_engine_demo_flag(self):
        status, dispatcher, _ = drive(["2"], demo_only=True)
        self.assertEqual(status, 0)
        dispatcher.run.assert_called_once_with("restore", ["--demo"])

    def test_noninteractive_menu_returns_error(self):
        with mock.patch("sys.stdin", io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(run_menu(mock.Mock(spec=EngineDispatcher)), 2)

    def test_menu_cannot_bypass_validation(self):
        status, dispatcher, out = drive(["1", "2", "0"], valid=False)
        self.assertEqual(status, 0)
        self.assertIn("exit code 127", out)
        dispatcher.run.assert_not_called()

    def test_back_then_single_exit(self):
        self.assertEqual(drive(["3", "0", "0"])[0], 0)
        self.assertEqual(drive(["0", "0"], demo_only=True)[0], 0)


if __name__ == "__main__":
    unittest.main()
