import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from termux_backup import cli
from termux_backup.dispatcher import EngineDispatcher


class CliTests(unittest.TestCase):
    def test_help_aliases(self):
        for args in (["help"], ["--help"]):
            with self.subTest(args=args), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(list(args)), 0)
                self.assertIn("termux-backup backup", out.getvalue())

    def test_version(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["--version"]), 0)
        self.assertIn(cli.__version__, out.getvalue())

    def test_about(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["about"]), 0)
        self.assertIn("Android Termux only", out.getvalue())

    def test_unknown_command_is_usage_error(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["nonsense"]), 2)
        self.assertIn("unknown command", err.getvalue())

    def test_no_args_noninteractive_does_not_wait(self):
        with mock.patch.object(cli.sys.stdin, "isatty", return_value=False), \
             mock.patch.object(cli.sys.stdout, "isatty", return_value=False), \
             contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main([]), 2)
        self.assertIn("no interactive terminal", err.getvalue())

    def test_backup_dispatch_propagates_exit_status(self):
        with mock.patch.object(cli, "validate_runtime", return_value=None), \
             mock.patch.object(cli.EngineDispatcher, "run", return_value=17) as run:
            self.assertEqual(cli.main(["backup"]), 17)
        run.assert_called_once_with("backup")

    def test_restore_argument_is_forwarded(self):
        with mock.patch.object(cli, "validate_runtime", return_value=None), \
             mock.patch.object(cli.EngineDispatcher, "run", return_value=0) as run:
            self.assertEqual(cli.main(["restore", "/tmp/saved backup"]), 0)
        run.assert_called_once_with("restore", ["/tmp/saved backup"])

    def test_demo_dispatch(self):
        for engine in ("backup", "restore"):
            with self.subTest(engine=engine), mock.patch.object(
                cli.EngineDispatcher, "run", return_value=0
            ) as run:
                self.assertEqual(cli.main(["demo", engine]), 0)
                run.assert_called_once_with(engine, ["--demo"])


class DispatcherTests(unittest.TestCase):
    def test_engine_paths_are_package_relative(self):
        dispatcher = EngineDispatcher()
        self.assertEqual(dispatcher.engine_path("backup").name, "Sep-Termux-Backup-v2.sh")
        self.assertEqual(dispatcher.engine_path("restore").name, "Sep-Termux-Restore-v2.sh")
        self.assertEqual(dispatcher.engine_path("backup").parent.name, "engines")

    def test_invalid_engine_rejected(self):
        with self.assertRaises(ValueError):
            EngineDispatcher().engine_path("other")

    def test_executes_engine_outside_checkout_and_propagates_status(self):
        with unittest.mock_tmpdir() as tmp:
            engine_dir = Path(tmp) / "engines"
            engine_dir.mkdir()
            engine = engine_dir / "Sep-Termux-Backup-v2.sh"
            engine.write_text("#!/bin/sh\nexit 23\n", encoding="utf-8")
            dispatcher = EngineDispatcher(engine_dir)
            with mock.patch.object(dispatcher, "bash_executable", return_value="/bin/sh"):
                self.assertEqual(dispatcher.run("backup"), 23)


if __name__ == "__main__":
    unittest.main()
