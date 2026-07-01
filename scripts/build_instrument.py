#!/usr/bin/env python3
# Licensed under the MIT License. See LICENSE file in the project root for full terms.
"""
build_instrument.py - Build a single REDCap instrument ZIP from a CSV.
"""

import csv
import os
import sys
import tempfile
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INSTRUMENTS_DIR = BASE_DIR / "instruments"
ZIPS_DIR = BASE_DIR / "zips"
CONFIG_FILE = BASE_DIR / "config" / "instrument_mapping.csv"


def load_mapping(path: Path) -> dict[str, dict]:
    mapping = {}
    if not path.exists():
        return mapping
    with open(path, "r") as f:
        for row in csv.DictReader(f):
            csv_fn = row.get("csv_filename", "").strip()
            if csv_fn:
                mapping[csv_fn] = row
    return mapping


def usage():
    print("Usage: build_instrument.py <csv_filename>")
    print()
    print("Examples:")
    print("  build_instrument.py apache_ii_severity_of_disease_classification_syste.csv")
    print("  build_instrument.py demographics.csv")
    print()
    print("Available instruments:")
    for p in sorted(INSTRUMENTS_DIR.glob("*.csv")):
        print(f"  {p.name}")
    if not list(INSTRUMENTS_DIR.glob("*.csv")):
        print("  No CSV files found")


def main():
    if len(sys.argv) < 2:
        usage()
        sys.exit(1)

    ZIPS_DIR.mkdir(parents=True, exist_ok=True)

    csv_filename = sys.argv[1]
    csv_path = INSTRUMENTS_DIR / csv_filename

    if not csv_path.exists():
        print(f"Error: CSV file not found: {csv_path}")
        print("Available CSV files:")
        for p in sorted(INSTRUMENTS_DIR.glob("*.csv")):
            print(f"  {p.name}")
        if not list(INSTRUMENTS_DIR.glob("*.csv")):
            print("  No CSV files found")
        sys.exit(1)

    mapping = load_mapping(CONFIG_FILE)
    if csv_filename in mapping:
        zip_filename = mapping[csv_filename].get("zip_filename", "").strip()
        description = mapping[csv_filename].get("description", "").strip()
    else:
        zip_filename = ""
        description = ""

    if not zip_filename:
        fallback = csv_filename.replace(".csv", ".zip")
        if mapping:
            print(f"Warning: No mapping found for {csv_filename}")
            print(f"Using default: {fallback}")
        zip_filename = fallback

    zip_path = ZIPS_DIR / zip_filename

    print(f"=== Building Instrument ===")
    print(f"  CSV: {csv_filename}")
    print(f"  ZIP: {zip_filename}")
    if description:
        print(f"  Description: {description}")

    required_col = "Variable / Field Name"
    with open(csv_path, "r") as f:
        header = f.readline()
        if required_col not in header:
            print("Error: CSV missing required column headers")
            print(f"Expected column: '{required_col}'")
            sys.exit(1)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir) / "instrument.csv"
        tmp_path.write_bytes(csv_path.read_bytes())

        zip_path = Path(zip_path)
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(tmp_path, "instrument.csv")

    size = zip_path.stat().st_size
    if size < 1024:
        size_str = f"{size} B"
    elif size < 1024**2:
        size_str = f"{size / 1024:.1f} KB"
    else:
        size_str = f"{size / 1024**2:.1f} MB"

    print(f"Successfully created: {zip_path} ({size_str})")


if __name__ == "__main__":
    main()
