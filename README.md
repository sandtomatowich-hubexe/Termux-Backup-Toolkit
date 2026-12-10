# Termux Backup Toolkit

A lightweight Python command-line interface for the existing Termux backup and restore engines. The Python package provides the menu, command dispatch, and pip entry point; Bash remains responsible for backup and restore operations.

**Supported environment:** Android Termux only. Linux and other platforms are not currently supported.

## Install

In Termux, install from PyPI once published:

```sh
python -m pip install termux-backup-toolkit
```

This repository branch is not published to PyPI. For local development, from a checkout:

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

The existing engines require Bash and Termux utilities including `tar`, `sha256sum`, `pkg`, `dpkg-query`, `du`, `df`, `awk`, `sed`, `xargs`, `mktemp`, `date`, `uname`, and `numfmt`. If dependencies are missing, the CLI reports the missing commands and shows a Termux package command. It does not install dependencies automatically.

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
