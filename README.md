# REDCap Instrument Pipeline

Maintain REDCap instrument definitions as CSV files in a git repository and build them into REDCap-ready ZIP files.

## Directory structure

```
redcap-instruments/
├── instruments/          # Source CSV files
├── zips/                 # Generated ZIP files
├── scripts/
│   ├── build_instrument.py      # Build one instrument
│   ├── build_all_instruments.py # Build all instruments
│   ├── validate_instrument.py   # Validate CSV format
│   └── validate_mapping.py      # Validate mapping against instruments/
├── config/
│   └── instrument_mapping.csv    # Maps CSV to ZIP names
└── .gitignore
```

## Setup

```bash
git clone <repo> redcap-instruments
cd redcap-instruments
chmod +x scripts/*.py
```

Place your instrument CSV files in `instruments/`. Add or update entries in `config/instrument_mapping.csv`:

```csv
csv_filename,zip_filename,description
demographics.csv,demographics_instrument.zip,Patient Demographics
```

## Usage

Build a single instrument:

```bash
./scripts/build_instrument.py demographics.csv
```

Build all instruments:

```bash
./scripts/build_all_instruments.py
```

Validate a CSV:

```bash
./scripts/validate_instrument.py instruments/demographics.csv
```

Check the mapping is in sync with the instruments directory:

```bash
./scripts/validate_mapping.py
./scripts/validate_mapping.py --fix          # add missing entries
./scripts/validate_mapping.py --fix --prune  # add missing, remove stale
```

## Workflow

1. Export or create a CSV and save it in `instruments/`.
2. Optionally validate the CSV.
3. Update `config/instrument_mapping.csv`.
4. Run the build script.
5. Upload the ZIP to REDCap via Data Dictionary import.
6. Commit changes to git.

## Quick reference

| Command | Action |
|---------|--------|
| `./scripts/build_instrument.py file.csv` | Build one instrument |
| `./scripts/build_all_instruments.py` | Build all instruments |
| `./scripts/validate_instrument.py file.csv` | Validate a CSV |
| `./scripts/validate_mapping.py` | Check mapping against files |
| `./scripts/validate_mapping.py --fix --prune` | Sync mapping to files |

## License

Dual-licensed:

- **REDCap instruments and documentation**: Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Python scripts and software**: MIT License.

See [LICENSE](LICENSE) for the full terms of both licenses.
