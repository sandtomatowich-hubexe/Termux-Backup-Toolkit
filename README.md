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
tbackup                 # Interactive menu (requires a terminal)
tbackup backup          # Run existing backup engine
tbackup restore         # Restore from the engine's default location
tbackup restore /path/to/Termux-Backup
tbackup demo            # Select backup or restore demo
tbackup demo backup
tbackup demo restore
tbackup help
tbackup about
tbackup --help
tbackup --version
```

With no arguments, a terminal session receives the menu. In non-interactive use, the command prints usage and returns a nonzero status instead of waiting for input. Engine output is passed through, and the engine's exit status is returned.

Demo commands invoke the corresponding existing engine with `--demo`. They are visual simulations, not real backups or restores.

## Runtime requirements

Checked before a real operation (backup and restore only need their own list):

- Backup: `bash sh cat cut date dpkg-query du gzip ls mkdir mktemp numfmt pkg rm sed sha256sum sleep tar uname`
- Restore: `apt-cache awk bash cat gzip mktemp pkg rm sha256sum sleep tar xargs`
- Optional, not checked: `clear stty getprop wc`, plus commands used only for the banner or best-effort steps

Missing commands are listed with a `pkg install` command. Nothing is installed automatically by the CLI. The restore engine itself runs `pkg update` and `pkg install` after you confirm. Demo mode needs only Bash for the CLI checks.

Exit codes: `2` invalid usage, `127` unsupported platform, missing dependency or engine; otherwise the engine's status.

## How backups work

- Run `termux-setup-storage` once. Backup refuses to run without shared storage.
- Each backup is built in `Termux-Backup-incomplete`, checked, then moved into place as `Termux-Backup`. If anything fails, the previous backup is untouched and the incomplete folder is deleted.
- The newest backup is `Termux-Backup`; the one before it is kept as `Termux-Backup-previous`. Older ones are deleted. Every backup is a full copy (not incremental), so keep enough free space for two.
- Restore the older one with `tbackup restore ~/storage/shared/Termux-Backup-previous`.
- Restore reinstalls the package list and restores HOME and `.termux`. It does **not** extract `termux-prefix.tar.gz`, and programs installed outside `pkg` (pip, npm, custom builds) are not reinstalled.
- Restore is meant for a fresh Termux install. Do not test it on a Termux you care about.

## Limitations

- Termux (Android) only; Linux is not supported.
- Restore extracts into the current HOME with no rollback, and an interrupted restore can leave partial state.
- Backups are full copies, with one previous backup kept.
- The Bash engines were changed in 2.1.0 (staging folder, previous-backup rotation, storage check, restore sanity checks). Archive names, file layout and checksum format are unchanged, so older backups still restore.
- Tested on Linux with a fake Termux folder, not on a real device.

## Development and tests

Run tests with `python -m unittest discover -s tests`. Build distributions with a PEP 517 frontend such as `python -m build`; inspect the wheel and sdist to confirm both `Sep-Termux-Backup-v2.sh` and `Sep-Termux-Restore-v2.sh` are present under `termux_backup/engines/`. The package build and Termux execution must be tested separately.

## Uninstall

```sh
python -m pip uninstall termux-backup-toolkit
```

Uninstall removes the Python distribution and its registered command. It does not remove user backups or shared Termux dependencies.
