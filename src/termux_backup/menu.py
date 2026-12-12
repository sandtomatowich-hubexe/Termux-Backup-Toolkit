from __future__ import annotations

import sys

from .dispatcher import EngineDispatcher
from .runtime import execute


MENU = """TERMUX BACKUP TOOLKIT

1. Backup
2. Restore
3. Demo Mode
4. Command Syntax
5. About
0. Exit
"""

DEMO_MENU = """DEMO MODE

1. Backup Demo
2. Restore Demo
0. Back
"""


def _read(prompt: str) -> str | None:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None


def _demo_menu(dispatcher: EngineDispatcher) -> int | None:
    """Return an exit status, or None when the user chooses Back."""
    while True:
        print("\n" + DEMO_MENU)
        choice = _read("Select demo mode: ")
        if choice is None:
            return 130
        if choice == "0":
            return None
        if choice in ("1", "2"):
            command = "backup" if choice == "1" else "restore"
            return execute(dispatcher, command, demo=True)
        print("Invalid selection. Enter 0, 1, or 2.")


def run_menu(dispatcher: EngineDispatcher, demo_only: bool = False) -> int:
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Error: the interactive menu requires a terminal.", file=sys.stderr)
        return 2

    if demo_only:
        status = _demo_menu(dispatcher)
        if status is not None:
            return status

    while True:
        print("\n" + MENU)
        choice = _read("Select an option: ")
        if choice is None:
            return 130
        if choice in ("1", "2"):
            command = "backup" if choice == "1" else "restore"
            status = execute(dispatcher, command)
            if status != 0:
                print(f"{command.title()} failed (exit code {status}).")
        elif choice == "3":
            status = _demo_menu(dispatcher)
            if status not in (None, 0, 130):
                print(f"Demo failed (exit code {status}).")
        elif choice == "4":
            from .cli import USAGE
            print("\n" + USAGE)
        elif choice == "5":
            from .cli import ABOUT
            print("\n" + ABOUT)
        elif choice == "0":
            return 0
        else:
            print("Invalid selection. Enter 0, 1, 2, 3, 4, or 5.")
