"""Generate a rename log CSV for files that were prefixed with YYYYMMDD_.

This script infers the original filename by removing the leading
YYYYMMDD_ prefix. It writes `rename_log.csv` into the target folder
with columns: timestamp,original_name,new_name,original_path,new_path.

Usage: python scripts/generate_rename_log.py "C:\path\to\folder"
"""

from __future__ import annotations

import csv
import re
import sys
from datetime import datetime
from pathlib import Path


PREFIX_RE = re.compile(r"^(\d{8})_(.+)$")


def generate_log(folder: Path) -> int:
    if not folder.exists() or not folder.is_dir():
        print(f"Folder not found: {folder}")
        return 1

    rows = []
    for p in sorted(folder.iterdir()):
        if not p.is_file():
            continue
        m = PREFIX_RE.match(p.name)
        if not m:
            continue
        inferred_original = m.group(2)
        rows.append(
            {
                "timestamp": datetime.now().isoformat(),
                "original_name": inferred_original,
                "new_name": p.name,
                "original_path": str((p.parent / inferred_original).resolve()),
                "new_path": str(p.resolve()),
            }
        )

    if not rows:
        print("No prefixed files found to log.")
        return 0

    out_path = folder / "rename_log.csv"
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["timestamp", "original_name", "new_name", "original_path", "new_path"],
        )
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    print(f"Wrote {len(rows)} entries to {out_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:]) if argv is None else argv
    if not argv:
        print("Usage: python scripts/generate_rename_log.py <folder>")
        return 2
    folder = Path(argv[0])
    return generate_log(folder)


if __name__ == "__main__":
    raise SystemExit(main())
