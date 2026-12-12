"""The single execution path shared by direct commands and the menu."""

from __future__ import annotations

import sys
from typing import Sequence

from .dispatcher import EngineDispatcher
from .platform import PACKAGES, is_termux, missing_runtime_dependencies


def validate_runtime(command: str) -> int | None:
    if not is_termux():
        print("Error: Termux Backup Toolkit currently supports Android Termux only.", file=sys.stderr)
        return 127
    missing = missing_runtime_dependencies(command)
    if not missing:
        return None
    print("Error: required commands are missing:", file=sys.stderr)
    for name in missing:
        print(f"  - {name} (package: {PACKAGES[name]})", file=sys.stderr)
    packages = " ".join(sorted({PACKAGES[name] for name in missing}))
    print(f"\nInstall them yourself with:\n  pkg install {packages}", file=sys.stderr)
    return 127


def execute(dispatcher: EngineDispatcher, command: str,
            arguments: Sequence[str] = (), demo: bool = False) -> int:
    """Run an engine. Demos only need Bash, which the dispatcher checks."""
    if demo:
        return dispatcher.run(command, ["--demo"])
    error = validate_runtime(command)
    if error is not None:
        return error
    return dispatcher.run(command, list(arguments))
