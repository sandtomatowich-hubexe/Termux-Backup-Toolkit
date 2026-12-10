from . import __version__


def is_termux() -> bool:
    """Return whether the process is running in an Android Termux environment."""
    import os

    prefix = os.environ.get("PREFIX", "")
    return prefix.startswith("/data/data/com.termux/files/usr")


def missing_runtime_dependencies() -> list[str]:
    """Return a sorted list of required executables unavailable on PATH."""
    import shutil

    required = (
        "bash",
        "tar",
        "sha256sum",
        "pkg",
        "dpkg-query",
        "du",
        "df",
        "awk",
        "sed",
        "xargs",
        "mktemp",
        "date",
        "uname",
        "numfmt",
    )
    return sorted(name for name in required if shutil.which(name) is None)
