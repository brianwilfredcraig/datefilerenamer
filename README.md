# Date-Based File Renamer

Standardize date formats in filenames by detecting dates in various formats and renaming files to `YYYYMMDD_filename` format.

## Features

- **Automatic Date Detection**: Detects dates in multiple formats (ISO 8601, US format, month names, etc.)
- **Smart Handling**: Skips files already formatted or without dates
- **Preview Mode**: See proposed changes before executing
- **Recursive Processing**: Process subdirectories recursively
- **Conflict Resolution**: Handles filename conflicts with numeric suffixes
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Installation

```bash
# Install from source
pip install -e .

# Install with development dependencies
pip install -e ".[dev]"

# Install with enhanced output (rich library for tables)
pip install -e ".[enhanced]"
```

## Usage

### Basic Usage

```bash
# Rename files in a folder
date-renamer /path/to/folder

# Or using Python module
python -m datefilerenamer /path/to/folder
```

### Preview Mode

```bash
# See what would change without actually renaming
date-renamer /path/to/folder --preview
```

### Recursive Processing

```bash
# Process all subdirectories
date-renamer /path/to/folder --recursive
```

### Quiet Mode

```bash
# Show only summary, no per-file output
date-renamer /path/to/folder --quiet
```

## Supported Date Formats

The application detects dates in various formats:

- **ISO 8601**: `2024-11-20`, `2024.11.20`, `20241120`
- **US Format**: `12-31-2024`, `12/31/2024`
- **European Format**: `31-12-2024`, `31/12/2024`
- **Month Names**: `Jan 5 2024`, `January 5, 2024`

When format is ambiguous (e.g., `05-03-2024`), ISO 8601 ordering is preferred (month before day).

## Examples

**Before:**
```
report_2024-01-15.pdf
data_12-31-2024.csv
notes_Jan_5_2024.txt
meeting-notes-2024-11-20.docx
```

**After:**
```
20240115_report.pdf
20241231_data.csv
20240105_notes.txt
20241120_meeting-notes.docx
```

## Edge Cases

- **Multiple dates**: Uses earliest chronological date
- **Already formatted**: Skips files starting with `YYYYMMDD_`
- **No dates**: Leaves files unchanged
- **Locked files**: Skips with error message
- **Filename conflicts**: Appends numeric suffix (e.g., `_2`, `_3`)

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=datefilerenamer --cov-report=html

# Format code
black datefilerenamer tests

# Lint code
ruff check datefilerenamer tests

# Type check
mypy datefilerenamer

# Install pre-commit hooks
pre-commit install
```

## Requirements

- Python 3.11+
- python-dateutil >= 2.8

## License

MIT License

## Version

1.0.0
