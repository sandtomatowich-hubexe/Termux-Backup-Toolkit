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


class MenuTests(unittest.TestCase):
    def test_invalid_choice_then_exit(self):
        dispatcher = mock.Mock(spec=EngineDispatcher)
        with mock.patch("termux_backup.menu.sys.stdin.isatty", return_value=True), \
             mock.patch("termux_backup.menu.sys.stdout.isatty", return_value=True), \
             mock.patch("builtins.input", side_effect=["abc", "0"]), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(run_menu(dispatcher), 0)
        self.assertIn("Invalid selection", out.getvalue())
        dispatcher.run.assert_not_called()

    def test_backup_selection_dispatches_engine(self):
        dispatcher = mock.Mock(spec=EngineDispatcher)
        dispatcher.run.return_value = 0
        with mock.patch("termux_backup.menu.sys.stdin.isatty", return_value=True), \
             mock.patch("termux_backup.menu.sys.stdout.isatty", return_value=True), \
             mock.patch("builtins.input", side_effect=["1"]), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run_menu(dispatcher), 0)
        dispatcher.run.assert_called_once_with("backup")

    def test_demo_selection_dispatches_engine_demo_flag(self):
        dispatcher = mock.Mock(spec=EngineDispatcher)
        with mock.patch("termux_backup.menu.sys.stdin.isatty", return_value=True), \
             mock.patch("termux_backup.menu.sys.stdout.isatty", return_value=True), \
             mock.patch("builtins.input", side_effect=["2"]), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run_menu(dispatcher, demo_only=True), 0)
        dispatcher.run.assert_called_once_with("restore", ["--demo"])

    def test_noninteractive_menu_returns_error(self):
        dispatcher = mock.Mock(spec=EngineDispatcher)
        with mock.patch("termux_backup.menu.sys.stdin.isatty", return_value=False), \
             mock.patch("termux_backup.menu.sys.stdout.isatty", return_value=False), \
             contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(run_menu(dispatcher), 2)


if __name__ == "__main__":
    unittest.main()
