#!/usr/bin/env python3
# Licensed under the MIT License. See LICENSE file in the project root for full terms.
"""
validate_mapping.py - Validate and update config/instrument_mapping.csv against instruments/ folder.

Checks:
  - CSV files in mapping exist in instruments/
  - CSV files in instruments/ are in the mapping
  - No duplicate entries in mapping

Usage:
  ./scripts/validate_mapping.py              # validate only
  ./scripts/validate_mapping.py --fix         # add missing entries, warn about stale
  ./scripts/validate_mapping.py --fix --prune # add missing + remove stale entries
"""

import argparse
import csv
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INSTRUMENTS_DIR = BASE_DIR / "instruments"
CONFIG_FILE = BASE_DIR / "config" / "instrument_mapping.csv"

FIELD_NAMES = ["csv_filename", "zip_filename", "description"]


def slug_to_name(csv_stem: str) -> str:
    """Turn 'apache_ii_severity_of_disease_classification_syste' into 'APACHE II Severity Score'."""
    name = csv_stem.replace("_", " ").strip()
    name = re.sub(r'\b\w+', lambda m: m.group(0).upper() if len(m.group(0)) <= 3 else m.group(0).capitalize(), name)
    return name


def default_zip_name(csv_filename: str) -> str:
    stem = Path(csv_filename).stem
    return f"{stem}.zip"


def default_description(csv_filename: str) -> str:
    stem = Path(csv_filename).stem
    return slug_to_name(stem)


def load_mapping(path: Path) -> tuple[list[dict], list[str]]:
    errors = []
    rows = []
    seen = set()
    if not path.exists():
        return [], [f"Mapping file not found: {path}"]

    with open(path, "r") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELD_NAMES:
            errors.append(f"Expected columns: {FIELD_NAMES}, got: {reader.fieldnames}")

        for i, row in enumerate(reader, start=2):
            csv_fn = row.get("csv_filename", "").strip()
            if not csv_fn:
                continue
            if csv_fn in seen:
                errors.append(f"Line {i}: Duplicate csv_filename '{csv_fn}'")
            seen.add(csv_fn)
            rows.append(row)

    return rows, errors


def list_instrument_files(dir_path: Path) -> set[str]:
    if not dir_path.exists():
        return set()
    return {p.name for p in dir_path.iterdir() if p.suffix.lower() == ".csv"}


def main():
    parser = argparse.ArgumentParser(description="Validate and update instrument mapping")
    parser.add_argument("--fix", action="store_true", help="Add missing CSV entries to mapping")
    parser.add_argument("--prune", action="store_true", help="Remove stale entries from mapping (implies --fix)")
    args = parser.parse_args()

    fix = args.fix or args.prune
    prune = args.prune
    exit_code = 0

    rows, load_errors = load_mapping(CONFIG_FILE)
    for err in load_errors:
        print(f"Error: {err}")
    if load_errors:
        if not fix:
            sys.exit(1)
        rows = []

    mapped_csvs = {r["csv_filename"]: r for r in rows}
    on_disk = list_instrument_files(INSTRUMENTS_DIR)

    # --- Check 1: stale entries (in mapping but not on disk) ---
    stale = [fn for fn in mapped_csvs if fn not in on_disk]
    for fn in stale:
        desc = mapped_csvs[fn].get("description", "")
        print(f"Stale: '{fn}' ({desc}) — CSV file not found in instruments/")

    if stale and prune:
        rows = [r for r in rows if r["csv_filename"] not in stale]
        print(f"Removed {len(stale)} stale entr{'y' if len(stale) == 1 else 'ies'} from mapping")
    elif stale and not fix:
        exit_code = 1

    # --- Check 2: missing entries (on disk but not in mapping) ---
    missing = sorted(on_disk - mapped_csvs.keys())
    for fn in missing:
        print(f"Missing: '{fn}' — not found in mapping")
        if fix:
            rows.append({
                "csv_filename": fn,
                "zip_filename": default_zip_name(fn),
                "description": default_description(fn),
            })
            print(f"  -> Added with zip={default_zip_name(fn)}, desc={default_description(fn)}")

    if missing and not fix:
        exit_code = 1

    # --- Check 3: duplicates (already caught in load) ---

    # --- Write updated mapping ---
    if fix and (stale or missing):
        rows.sort(key=lambda r: r["csv_filename"])
        with open(CONFIG_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELD_NAMES)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Updated {CONFIG_FILE}")

    # Summary
    if not stale and not missing:
        print("Mapping is up to date — all CSV files accounted for.")

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
