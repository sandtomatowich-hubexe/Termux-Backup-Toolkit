import os
import shutil
import subprocess
from pathlib import Path
from typing import Sequence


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
        termux_bash = "/data/data/com.termux/files/usr/bin/bash"
        if os.path.isfile(termux_bash):
            return termux_bash
        system_bash = shutil.which("bash")
        if system_bash:
            return system_bash
        raise FileNotFoundError("Bash is required to run the backup and restore engines")

    def run(self, name: str, arguments: Sequence[str] = ()) -> int:
        engine = self.engine_path(name)
        if not engine.is_file():
            print(f"Error: bundled engine not found: {engine}", file=os.sys.stderr)
            return 127

        command = [self.bash_executable(), str(engine), *arguments]
        try:
            result = subprocess.run(command, check=False)
            return result.returncode
        except KeyboardInterrupt:
            return 130
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=os.sys.stderr)
            return 127
