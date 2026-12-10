from __future__ import annotations

import sys

from .dispatcher import EngineDispatcher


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


def run_menu(dispatcher: EngineDispatcher, demo_only: bool = False) -> int:
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Error: the interactive menu requires a terminal.", file=sys.stderr)
        return 2

    while True:
        print("\n" + (DEMO_MENU if demo_only else MENU))
        prompt = "Select demo mode: " if demo_only else "Select an option: "
        try:
            choice = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 130

        if demo_only:
            if choice == "1":
                return dispatcher.run("backup", ["--demo"])
            if choice == "2":
                return dispatcher.run("restore", ["--demo"])
            if choice == "0":
                return run_menu(dispatcher)
            print("Invalid selection. Enter 0, 1, or 2.")
            continue

        if choice == "1":
            status = dispatcher.run("backup")
            if status != 0:
                print(f"Backup failed (exit code {status}).")
        elif choice == "2":
            status = dispatcher.run("restore")
            if status != 0:
                print(f"Restore failed (exit code {status}).")
        elif choice == "3":
            status = run_menu(dispatcher, demo_only=True)
            if status not in (0, 130):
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
