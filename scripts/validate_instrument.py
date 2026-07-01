#!/usr/bin/env python3
# Licensed under the MIT License. See LICENSE file in the project root for full terms.
"""
validate_instrument.py - Validate REDCap instrument CSV format
"""

import csv
import sys
from pathlib import Path

REQUIRED_COLUMNS = [
    'Variable / Field Name',
    'Form Name',
    'Section Header',
    'Field Type',
    'Field Label',
    'Choices, Calculations, OR Slider Labels',
    'Field Note',
    'Text Validation Type OR Show Slider Number',
    'Text Validation Min',
    'Text Validation Max',
    'Identifier?',
    'Branching Logic (Show field only if...)',
    'Required Field?',
    'Custom Alignment',
    'Question Number (surveys only)',
    'Matrix Group Name',
    'Matrix Ranking?',
    'Field Annotation'
]

def validate_instrument(csv_path):
    """Validate a REDCap instrument CSV file"""

    errors = []
    warnings = []

    # Check file exists
    if not csv_path.exists():
        return False, [f"File not found: {csv_path}"]

    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)

            # Check required columns
            missing_cols = [col for col in REQUIRED_COLUMNS if col not in reader.fieldnames]
            if missing_cols:
                errors.append(f"Missing columns: {', '.join(missing_cols)}")

            # Check for duplicate field names
            field_names = [row.get('Variable / Field Name', '') for row in reader]
            duplicates = [name for name in set(field_names) if field_names.count(name) > 1 and name]
            if duplicates:
                warnings.append(f"Duplicate field names: {', '.join(duplicates)}")

            # Check for empty required fields (optional)
            # Could add more validation here

    except Exception as e:
        errors.append(f"Error reading file: {e}")

    return len(errors) == 0, errors + warnings

def main():
    if len(sys.argv) < 2:
        print("Usage: validate_instrument.py <csv_file>")
        sys.exit(1)

    csv_path = Path(sys.argv[1])
    is_valid, messages = validate_instrument(csv_path)

    if messages:
        print("\nValidation Results:")
        for msg in messages:
            prefix = "Error" if "error" in msg.lower() or "missing" in msg.lower() else "Warning"
            print(f"{prefix}: {msg}")

    if is_valid:
        print("\nCSV is valid!")
        sys.exit(0)
    else:
        print("\nCSV has errors. Please fix before building.")
        sys.exit(1)

if __name__ == "__main__":
    main()
