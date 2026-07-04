#!/usr/bin/env python3
"""Folder backup — zip a folder with timestamped archives and rotation.

Creates `backups/<name>-YYYYMMDD-HHMMSS.zip` from the source folder and keeps
only the newest N archives (rotation), so backups never eat the disk.
Standard library only; pairs well with cron / Task Scheduler.

Usage:
    python backup.py <source_folder> [--dest backups] [--keep 7]
    python backup.py ~/Documents/projects --keep 14
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from datetime import datetime
from pathlib import Path

# Folders that never belong in a backup archive.
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".idea", ".vscode"}


def iter_files(source: Path):
    """Yield files under `source`, skipping junk directories."""
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        yield path


def create_backup(source: Path, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    archive = dest / f"{source.name}-{stamp}.zip"

    count = 0
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in iter_files(source):
            zf.write(path, path.relative_to(source))
            count += 1

    size_mb = archive.stat().st_size / 1024 / 1024
    print(f"created {archive.name}  ({count} files, {size_mb:.1f} MB)")
    return archive


def rotate(dest: Path, prefix: str, keep: int) -> None:
    """Delete the oldest archives beyond the newest `keep`."""
    archives = sorted(dest.glob(f"{prefix}-*.zip"))
    for old in archives[:-keep] if keep > 0 else []:
        old.unlink()
        print(f"rotated out {old.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Zip a folder with rotation.")
    parser.add_argument("source", help="folder to back up")
    parser.add_argument("--dest", default="backups", help="where to store archives (default: ./backups)")
    parser.add_argument("--keep", type=int, default=7, help="how many archives to keep (default: 7)")
    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    if not source.is_dir():
        sys.exit(f"not a folder: {source}")

    dest = Path(args.dest).expanduser().resolve()
    if dest == source or dest in source.parents:
        # Backing up into itself would snowball each run.
        sys.exit("destination must be outside the source folder")

    create_backup(source, dest)
    rotate(dest, source.name, args.keep)


if __name__ == "__main__":
    main()
