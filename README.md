# Termux Backup Toolkit

A lightweight Python command-line interface for the existing Termux backup and restore engines. The Python package provides the menu, command dispatch, and pip entry point; Bash remains responsible for backup and restore operations.

**Supported environment:** Android Termux only. Linux and other platforms are not currently supported.

## Install

This package is not published to PyPI. In Termux, from a checkout:

```sh
python -m pip install .
```

Pip provides its own installation/download display; the toolkit does not emulate it. Installation does not install Termux system packages or alter shell startup files.

## Usage

```sh
termux-backup                 # Interactive menu (requires a terminal)
termux-backup backup          # Run existing backup engine
termux-backup restore         # Restore from the engine's default location
termux-backup restore /path/to/Termux-Backup
termux-backup demo            # Select backup or restore demo
termux-backup demo backup
termux-backup demo restore
termux-backup help
termux-backup about
termux-backup --help
termux-backup --version
```

With no arguments, a terminal session receives the menu. In non-interactive use, the command prints usage and returns a nonzero status instead of waiting for input. Engine output is passed through, and the engine's exit status is returned.

Demo commands invoke the corresponding existing engine with `--demo`. They are visual simulations, not real backups or restores.

## Runtime requirements

Checked before a real operation (backup and restore only need their own list):

- Backup: `bash sh cat cut date dpkg-query du gzip ls mkdir mktemp numfmt pkg rm sed sha256sum sleep tar uname`
- Restore: `awk bash cat gzip mktemp pkg rm sha256sum sleep tar xargs`
- Optional, not checked: `clear stty getprop wc`, plus commands used only for the banner or best-effort steps

Missing commands are listed with a `pkg install` command. Nothing is installed automatically by the CLI. The restore engine itself runs `pkg update` and `pkg install` after you confirm. Demo mode needs only Bash for the CLI checks.

Exit codes: `2` invalid usage, `127` unsupported platform, missing dependency or engine; otherwise the engine's status.

**Name conflict:** Termux's `termux-tools` package also provides a `termux-backup` command. Installing this package can overwrite it, and uninstalling can remove it. `pkg reinstall termux-tools` should restore it.

## Before you rely on a backup

- Run `termux-setup-storage` first. Without it the backup directory is created inside HOME, not in shared storage.
- The restore engine does **not** extract `termux-prefix.tar.gz`. It reinstalls the package list and restores HOME and `.termux`.

## Existing engine behavior and limitations

The original Bash engines are retained as the operation layer. Backup naming, archive layout, manifest/checksum format, package list, metadata, progress display, restore behavior, and existing backups are intended to remain compatible.

The engines have previously identified limitations: selected errors are ignored by the scripts, restore extracts into the current HOME without a rollback mechanism, and interrupted operations may leave partial state. These are not changed by the Python integration. Review the engine behavior and ensure you have a separate copy of important data before restoring.

## Development and tests

Run tests with `python -m unittest discover -s tests`. Build distributions with a PEP 517 frontend such as `python -m build`; inspect the wheel and sdist to confirm both `Sep-Termux-Backup-v2.sh` and `Sep-Termux-Restore-v2.sh` are present under `termux_backup/engines/`. The package build and Termux execution must be tested separately.

## Uninstall

```sh
python -m pip uninstall termux-backup-toolkit
```

Uninstall removes the Python distribution and its registered command. It does not remove user backups or shared Termux dependencies.
