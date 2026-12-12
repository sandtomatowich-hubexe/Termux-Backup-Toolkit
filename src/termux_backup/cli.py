from __future__ import annotations

import sys

from . import __version__
from .dispatcher import EngineDispatcher
from .menu import run_menu
from .runtime import execute


USAGE = """Usage:
  termux-backup
  termux-backup backup
  termux-backup restore [BACKUP_DIR]
  termux-backup demo
  termux-backup demo backup
  termux-backup demo restore
  termux-backup help
  termux-backup about
  termux-backup --help
  termux-backup --version
"""


ABOUT = f"""TERMUX BACKUP TOOLKIT
Version: {__version__}
Description: Lightweight backup and restore tooling for Android Termux.
Developer: Sep
Repository: https://github.com/sandtomatowich-hubexe/Termux-Backup-Toolkit
Supported environment: Android Termux only
"""


def usage_error(message: str) -> int:
    print(f"Error: {message}", file=sys.stderr)
    print(USAGE, file=sys.stderr)
    return 2


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)

    if not args:
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            return usage_error("no interactive terminal detected.")
        return run_menu(EngineDispatcher())

    command, rest = args[0], args[1:]
    info = {
        "help": USAGE, "--help": USAGE,
        "version": __version__, "--version": __version__,
        "about": ABOUT, "--about": ABOUT,
    }

    if command in info:
        if rest:
            return usage_error(f"unexpected argument: {rest[0]}")
        print(info[command])
        return 0
    if command == "backup":
        if rest:
            return usage_error(f"unexpected argument: {rest[0]}")
        return execute(EngineDispatcher(), "backup")
    if command == "restore":
        if len(rest) > 1:
            return usage_error(f"unexpected argument: {rest[1]}")
        # The engine reads "" as the default path and "--demo" as a flag.
        if rest and (not rest[0] or rest[0].startswith("-")):
            return usage_error(f"invalid backup directory: {rest[0]!r}")
        return execute(EngineDispatcher(), "restore", rest)
    if command == "demo":
        if not rest:
            return run_menu(EngineDispatcher(), demo_only=True)
        if len(rest) > 1:
            return usage_error(f"unexpected argument: {rest[1]}")
        if rest[0] not in ("backup", "restore"):
            return usage_error("demo mode must be 'backup' or 'restore'.")
        return execute(EngineDispatcher(), rest[0], demo=True)

    return usage_error(f"unknown command: {command}")


if __name__ == "__main__":
    raise SystemExit(main())
