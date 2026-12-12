from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Sequence

TERMUX_BASH = "/data/data/com.termux/files/usr/bin/bash"


class EngineDispatcher:
    """Dispatch commands to the bundled Bash engines without changing them."""

    def __init__(self, engine_dir: Path | None = None) -> None:
        self.engine_dir = engine_dir or Path(__file__).resolve().parent / "engines"

    def engine_path(self, name: str) -> Path:
        if name not in {"backup", "restore"}:
            raise ValueError(f"Unknown engine: {name}")
        suffix = "Backup" if name == "backup" else "Restore"
        return self.engine_dir / f"Sep-Termux-{suffix}-v2.sh"

    def bash_executable(self) -> str:
        if os.path.isfile(TERMUX_BASH):
            return TERMUX_BASH
        found = shutil.which("bash")
        if found:
            return found
        raise FileNotFoundError("Bash not found. In Termux run: pkg install bash")

    def run(self, name: str, arguments: Sequence[str] = ()) -> int:
        engine = self.engine_path(name)
        if not engine.is_file():
            print(f"Error: bundled engine not found: {engine}\nReinstall termux-backup-toolkit.",
                  file=sys.stderr)
            return 127
        try:
            process = subprocess.Popen([self.bash_executable(), str(engine), *arguments])
        except OSError as exc:
            print(f"Error: could not start the {name} engine: {exc}", file=sys.stderr)
            return 127
        while True:
            try:
                code = process.wait()
                break
            except KeyboardInterrupt:
                # Ctrl+C also reaches the engine; let its own trap clean up.
                continue
        if code < 0:
            print(f"Error: {name} engine was terminated by signal {-code}.", file=sys.stderr)
            return 128 - code
        return code
