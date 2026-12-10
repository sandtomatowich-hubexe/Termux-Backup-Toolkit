from __future__ import annotations

import sys

from . import __version__
from .dispatcher import EngineDispatcher
from .menu import run_menu
from .platform import is_termux, missing_runtime_dependencies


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


def print_dependency_guidance(missing: list[str]) -> int:
    print("Error: required runtime dependencies are missing:", file=sys.stderr)
    for name in missing:
        print(f"  - {name}", file=sys.stderr)
    print("\nThese utilities are required by the existing Bash backup/restore engines.", file=sys.stderr)
    print("In Termux, inspect package availability and install dependencies explicitly, for example:", file=sys.stderr)
    print("  pkg install bash tar coreutils dpkg-procps pkg-config", file=sys.stderr)
    print("\nThe toolkit does not install system packages automatically.", file=sys.stderr)
    return 127


def validate_runtime() -> int | None:
    if not is_termux():
        print("Error: Termux Backup Toolkit currently supports Android Termux only.", file=sys.stderr)
        return 127

    missing = missing_runtime_dependencies()
    if missing:
        return print_dependency_guidance(missing)
    return None


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)

    if args in (["--help"], ["help"]):
        print(USAGE)
        return 0
    if args in (["--version"], ["version"]):
        print(__version__)
        return 0
    if args in (["--about"], ["about"]):
        print(ABOUT)
        return 0

    if not args:
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            print("Error: no interactive terminal detected.", file=sys.stderr)
            print(USAGE, file=sys.stderr)
            return 2
        return run_menu(EngineDispatcher())

    dispatcher = EngineDispatcher()
    command = args[0]

    if command == "backup":
        runtime_error = validate_runtime()
        return runtime_error if runtime_error is not None else dispatcher.run("backup")
    if command == "restore":
        runtime_error = validate_runtime()
        return runtime_error if runtime_error is not None else dispatcher.run("restore", args[1:])
    if command == "demo":
        if len(args) == 1:
            return run_menu(EngineDispatcher(), demo_only=True)
        if args[1] == "backup":
            return dispatcher.run("backup", ["--demo"])
        if args[1] == "restore":
            return dispatcher.run("restore", ["--demo"])
        print("Error: demo mode must be 'backup' or 'restore'.", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2

    print(f"Error: unknown command: {command}", file=sys.stderr)
    print(USAGE, file=sys.stderr)
    return 2
