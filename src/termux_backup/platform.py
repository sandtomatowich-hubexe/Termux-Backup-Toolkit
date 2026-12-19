"""Platform and dependency checks. Lists reflect commands used by the bundled engines."""

from __future__ import annotations

import os
import shutil

TERMUX_PREFIX = "/data/data/com.termux/files/usr"

# command -> Termux package that provides it
PACKAGES = {
    "apt-cache": "apt", "awk": "gawk", "bash": "bash", "cat": "coreutils", "cut": "coreutils",
    "date": "coreutils", "df": "coreutils", "dpkg-query": "dpkg", "du": "coreutils",
    "gzip": "gzip", "ls": "coreutils", "mkdir": "coreutils", "mktemp": "coreutils",
    "numfmt": "coreutils", "pkg": "termux-tools", "rm": "coreutils", "sed": "sed",
    "sh": "dash", "sha256sum": "coreutils", "sleep": "coreutils", "tar": "tar",
    "uname": "coreutils", "xargs": "findutils",
}

# Optional and therefore not checked: clear, stty, getprop, wc; also df/awk for
# backup and du/cut/df/date/chmod for restore (banner or best-effort use only).
REQUIRED = {
    "backup": (
        "bash", "cat", "cut", "date", "dpkg-query", "du", "gzip", "ls", "mkdir",
        "mktemp", "numfmt", "pkg", "rm", "sed", "sh", "sha256sum", "sleep", "tar",
        "uname",
    ),
    "restore": (
        "apt-cache", "awk", "bash", "cat", "gzip", "mktemp", "pkg", "rm", "sha256sum", "sleep",
        "tar", "xargs",
    ),
}


def is_termux() -> bool:
    """Return whether the process is running in an Android Termux environment."""
    prefix = os.environ.get("PREFIX", "").rstrip("/")
    return prefix == TERMUX_PREFIX


def missing_runtime_dependencies(command: str) -> list[str]:
    """Return mandatory executables for `command` that are not on PATH."""
    return sorted(name for name in REQUIRED[command] if shutil.which(name) is None)
