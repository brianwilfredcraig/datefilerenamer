"""Rollback renames using a rename_log.csv produced by the tool.

The CSV is expected to have columns: timestamp,original_name,new_name,original_path,new_path

Usage examples:
  - Dry run (default):
      python scripts/rollback_from_log.py "C:\path\to\folder"
  - Apply rollback (perform renames):
      python scripts/rollback_from_log.py "C:\path\to\folder" --apply
  - Create backups prior to renaming:
      python scripts/rollback_from_log.py "C:\path\to\folder" --apply --backup

Behavior and safety:
  - By default the script performs a dry-run and prints planned actions.
  - When applying, if the original path already exists, the script will resolve
    the conflict by appending "_rollbackN" before the extension until an available
    name is found (and will report that). This prevents accidental overwrites.
  - If --backup is given, copies the current file (the one with the prefixed name)
    into a timestamped backup directory before attempting to rename.

Returns non-zero exit code on fatal errors.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict


def read_csv(csv_path: Path) -> List[Dict[str, str]]:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    rows: List[Dict[str, str]] = []
    with csv_path.open("r", newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            rows.append(r)
    return rows


def resolve_conflict(target: Path) -> Path:
    """If target exists, append _rollbackN before suffix until free."""
    if not target.exists():
        return target
    stem = target.stem
    suffix = target.suffix
    parent = target.parent
    n = 1
    while True:
        candidate = parent / f"{stem}_rollback{n}{suffix}"
        if not candidate.exists():
            return candidate
        n += 1


def ensure_backup_dir(folder: Path) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = folder / f".datefilerenamer_rollback_backup_{ts}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    return backup_dir


def rollback_from_rows(rows: List[Dict[str, str]], apply: bool = False, backup: bool = False, folder: Path | None = None) -> int:
    actions = []
    for r in rows:
        new_path = Path(r.get("new_path", ""))
        original_path = Path(r.get("original_path", ""))
        if not new_path.exists():
            # Nothing to rollback for this row
            actions.append((str(new_path), str(original_path), "missing_new"))
            continue
        # Determine final target path (resolve conflicts)
        final_target = original_path
        if final_target.exists():
            resolved = resolve_conflict(final_target)
            actions.append((str(new_path), str(resolved), "conflict_resolved"))
            final_target = resolved
        else:
            actions.append((str(new_path), str(final_target), "ok"))

    # Print planned actions
    print("Planned rollback actions:")
    for src, dst, status in actions:
        print(f"  {src} -> {dst} [{status}]")

    if not apply:
        print("\nDry run complete. Use --apply to perform the renames.")
        return 0

    # Apply operations
    backup_dir = None
    if backup:
        # If folder provided, place backup inside it; else use parent of first row
        base = folder if folder is not None else Path(rows[0].get("new_path", "")).parent
        backup_dir = ensure_backup_dir(base)
        print(f"Backups will be written to: {backup_dir}")

    errors = []
    for (src_str, dst_str, status) in actions:
        src = Path(src_str)
        dst = Path(dst_str)
        try:
            if backup and backup_dir is not None:
                try:
                    shutil.copy2(src, backup_dir / src.name)
                except Exception as e:
                    errors.append((src_str, dst_str, f"backup_failed: {e}"))
                    print(f"Backup failed for {src}: {e}")
                    continue
            # Ensure parent exists for destination
            dst.parent.mkdir(parents=True, exist_ok=True)
            src.rename(dst)
            print(f"Renamed: {src} -> {dst}")
        except Exception as e:
            errors.append((src_str, dst_str, str(e)))
            print(f"Failed to rename {src} -> {dst}: {e}")

    if errors:
        print(f"\nCompleted with {len(errors)} errors")
        return 2
    else:
        print("\nRollback applied successfully")
        return 0


def main(argv: List[str] | None = None) -> int:
    argv = list(sys.argv[1:]) if argv is None else argv
    parser = argparse.ArgumentParser(description="Rollback renames using rename_log.csv")
    parser.add_argument("folder", help="Folder containing rename_log.csv (or a CSV path)")
    parser.add_argument("--apply", action="store_true", help="Perform the renames (default is dry-run)")
    parser.add_argument("--backup", action="store_true", help="Copy current files to a backup folder before renaming")
    args = parser.parse_args(argv)

    csv_path = Path(args.folder)
    # If folder passed is a directory, look for rename_log.csv inside it
    if csv_path.is_dir():
        csv_path = csv_path / "rename_log.csv"

    try:
        rows = read_csv(csv_path)
    except Exception as e:
        print(f"Failed to read CSV: {e}")
        return 1

    folder_arg = Path(args.folder) if Path(args.folder).is_dir() else None
    return rollback_from_rows(rows, apply=args.apply, backup=args.backup, folder=folder_arg)


if __name__ == "__main__":
    raise SystemExit(main())
