#!/usr/bin/env python3
# Licensed under the MIT License. See LICENSE file in the project root for full terms.
"""
build_all_instruments.py - Build all REDCap instruments from the mapping file.
"""

import csv
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = BASE_DIR / "config" / "instrument_mapping.csv"
SCRIPT = BASE_DIR / "scripts" / "build_instrument.py"


def main():
    print("=== Building All REDCap Instruments ===")

    if not CONFIG_FILE.exists():
        print(f"Error: Config file not found: {CONFIG_FILE}")
        print("Create config/instrument_mapping.csv with:")
        print("csv_filename,zip_filename,description")
        print("your_instrument.csv,your_zip.zip,Description")
        sys.exit(1)

    rows = []
    with open(CONFIG_FILE, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            csv_fn = row.get("csv_filename", "").strip()
            if csv_fn:
                rows.append(row)

    total = len(rows)
    print(f"Found {total} instruments to build")

    success = 0
    failure = 0

    for row in rows:
        csv_filename = row["csv_filename"]
        description = row.get("description", csv_filename)
        print(f"\n{description}")

        result = subprocess.run(
            [sys.executable, str(SCRIPT), csv_filename],
            capture_output=False,
        )
        if result.returncode == 0:
            success += 1
        else:
            failure += 1

    print(f"\n=== Build Complete ===")
    print(f"Successful: {success}")
    if failure:
        print(f"Failed: {failure}")
    print(f"Output directory: {BASE_DIR / 'zips'}/")

    sys.exit(1 if failure else 0)


if __name__ == "__main__":
    main()
