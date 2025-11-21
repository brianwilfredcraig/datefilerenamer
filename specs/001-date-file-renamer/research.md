# Research: Date-Based File Renamer

**Phase**: 0 - Outline & Research  
**Date**: 2025-11-20  
**Purpose**: Resolve technical unknowns and establish best practices for Python-based date parsing and file renaming

## Research Tasks Completed

### 1. Python Date Parsing Libraries

**Decision**: Use python-dateutil library

**Rationale**:
- **Industry Standard**: Most widely used Python library for flexible date parsing
- **Fuzzy Parsing**: Can extract dates from strings with surrounding text (e.g., "report_2024-01-15_final.pdf")
- **Format Detection**: Automatically handles multiple formats without explicit format strings
- **Robust Validation**: Built-in date validation prevents accepting invalid dates like 2024-13-45
- **Lightweight**: Single dependency, ~250KB installed, actively maintained
- **ISO 8601 Support**: Native support for ISO format preference via dayfirst parameter

**Alternatives Considered**:
- **Custom Regex**: Would require maintaining complex patterns, error-prone for edge cases, no validation
- **datetime.strptime**: Requires explicit format strings, doesn't handle fuzzy matching
- **pandas.to_datetime**: Overkill for CLI tool (heavy dependency ~40MB), designed for DataFrame operations
- **arrow library**: Similar features to dateutil but less mature, smaller community

**Implementation Approach**:
```python
from dateutil import parser
from datetime import datetime

def parse_date_from_filename(filename: str) -> datetime | None:
    try:
        # fuzzy=True extracts dates from text with other characters
        # dayfirst=False prefers MM-DD over DD-MM for ambiguous cases (ISO preference)
        date = parser.parse(filename, fuzzy=True, dayfirst=False)
        return date
    except (ValueError, parser.ParserError):
        return None  # No valid date found
```

---

### 2. CLI Best Practices for Python

**Decision**: Use argparse with rich for enhanced output

**Rationale**:
- **argparse**: Built-in standard library, no dependencies, comprehensive argument handling
- **rich library**: Optional enhancement for colored output, progress display, tables
  - Degrades gracefully to plain text if terminal doesn't support colors
  - Provides clean table formatting for preview mode
  - Built-in progress bar support

**CLI Structure Best Practices**:
```python
# Argument structure
date-renamer /path/to/folder [options]

# Options:
--preview, -p         # Dry-run mode, show changes without executing
--recursive, -r       # Process subdirectories
--verbose, -v         # Show detailed output per file
--quiet, -q           # Suppress progress, only show summary
--help, -h            # Show comprehensive help
```

**Alternatives Considered**:
- **click library**: Popular but adds dependency, argparse sufficient for our needs
- **typer library**: Modern but newer, less widespread adoption
- **Plain argparse**: Chosen as baseline, rich as optional enhancement

---

### 3. Cross-Platform File Operations

**Decision**: Use pathlib exclusively for all file operations

**Rationale**:
- **Built-in**: Standard library since Python 3.4
- **Cross-Platform**: Handles Windows/Unix path differences automatically
- **Type-Safe**: Path objects are more explicit than string paths
- **Modern API**: Object-oriented interface cleaner than os.path

**Key Operations**:
```python
from pathlib import Path

# Scanning
folder = Path("/path/to/folder")
files = list(folder.iterdir())  # Non-recursive
files_recursive = list(folder.rglob("*"))  # Recursive

# File properties
file.name          # Filename with extension
file.stem          # Filename without extension
file.suffix        # Extension including dot
file.stat().st_size  # File size
file.exists()      # Check existence

# Renaming
file.rename(new_path)  # Atomic operation on same filesystem
```

**Edge Cases Handled**:
- **Filename Length**: Check `len(new_name) <= 255` before rename
- **Permissions**: Catch `PermissionError` for read-only files
- **Locked Files**: Catch `OSError` for files in use
- **Special Characters**: pathlib handles OS-specific restrictions automatically

---

### 4. Multiple Date Handling Strategy

**Decision**: Extract all dates, sort chronologically, use earliest

**Rationale**:
- Aligns with historical record-keeping best practices
- Consistent and predictable behavior
- Original creation/event date typically most meaningful

**Implementation**:
```python
import re
from datetime import datetime
from dateutil import parser

def find_all_dates(filename: str) -> list[datetime]:
    """Extract all potential dates from filename."""
    dates = []
    
    # Use regex to find date-like patterns first
    # Then validate each with dateutil.parser
    patterns = [
        r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
        r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY or DD-MM-YYYY
        r'\d{8}',              # YYYYMMDD
        r'[A-Za-z]{3,}\s+\d{1,2},?\s+\d{4}',  # Month DD, YYYY
    ]
    
    for pattern in patterns:
        for match in re.finditer(pattern, filename):
            try:
                date = parser.parse(match.group(), fuzzy=False)
                dates.append(date)
            except (ValueError, parser.ParserError):
                continue
    
    return sorted(dates)  # Chronologically earliest first

def get_earliest_date(filename: str) -> datetime | None:
    dates = find_all_dates(filename)
    return dates[0] if dates else None
```

---

### 5. Already-Formatted File Detection

**Decision**: Regex pattern match at start of filename

**Rationale**:
- Fast pattern matching with `^` anchor
- Avoids false positives from dates elsewhere in filename
- Validates that YYYYMMDD is followed by underscore separator

**Implementation**:
```python
import re

def is_already_formatted(filename: str) -> bool:
    """Check if filename already starts with YYYYMMDD_ format."""
    pattern = r'^\d{8}_'
    return bool(re.match(pattern, filename))

# Usage
if is_already_formatted(file.name):
    logger.info(f"SKIP: {file.name} (already formatted)")
    continue
```

---

### 6. Conflict Resolution Strategy

**Decision**: Append incremental suffix (_2, _3, etc.)

**Rationale**:
- No data loss - every file gets unique name
- Predictable pattern users can understand
- Simple to implement and test

**Implementation**:
```python
from pathlib import Path

def resolve_conflict(target_path: Path) -> Path:
    """Generate unique filename if target already exists."""
    if not target_path.exists():
        return target_path
    
    stem = target_path.stem
    suffix = target_path.suffix
    parent = target_path.parent
    
    counter = 2
    while True:
        new_name = f"{stem}_{counter}{suffix}"
        new_path = parent / new_name
        if not new_path.exists():
            return new_path
        counter += 1
```

---

### 7. Testing Strategy

**Decision**: pytest with temporary directories and fixtures

**Test Pyramid**:
- **Unit Tests (60%)**: Fast, isolated tests for date parsing, filename manipulation
- **Integration Tests (30%)**: Real file operations in temp directories
- **Contract Tests (10%)**: CLI interface, output format validation

**Key Testing Patterns**:
```python
import pytest
from pathlib import Path
import tempfile

@pytest.fixture
def temp_folder():
    """Create temporary folder with test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        folder = Path(tmpdir)
        # Create test files
        (folder / "report_2024-01-15.pdf").touch()
        (folder / "data_12-31-2024.csv").touch()
        yield folder

def test_basic_rename(temp_folder):
    # Test with real files in isolated environment
    result = process_folder(temp_folder, preview=False)
    assert (temp_folder / "20240115_report.pdf").exists()
```

**Coverage Targets**:
- Date parsing functions: 100% (critical path)
- File renaming logic: 100% (critical path)
- CLI interface: 80%
- Error handling: 100%

---

### 8. Error Handling and Logging

**Decision**: Custom exceptions with structured logging

**Exception Hierarchy**:
```python
class DateRenamerError(Exception):
    """Base exception for date renamer errors."""
    pass

class InvalidDateFormat(DateRenamerError):
    """Raised when date pattern doesn't represent valid date."""
    pass

class FileConflictError(DateRenamerError):
    """Raised when rename would overwrite existing file."""
    pass

class PermissionDeniedError(DateRenamerError):
    """Raised when lacking permissions for file operation."""
    pass
```

**Logging Strategy**:
- **Per-File Output**: Show each file as processed (user requirement)
- **Summary Stats**: Total files, renamed, skipped, errors
- **Error Details**: Specific file and reason for each error
- **Dry-Run Distinction**: Clear "[PREVIEW]" prefix in preview mode

**Output Format**:
```
[PROCESSING] report_2024-01-15.pdf → 20240115_report.pdf
[SKIP] 20241120_data.csv (already formatted)
[SKIP] notes.txt (no date found)
[ERROR] locked_file.pdf (Permission denied - file is locked)

Summary:
  Total files: 150
  Renamed: 142
  Skipped: 7
  Errors: 1
```

---

## Technology Stack Summary

| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| Language | Python | 3.11+ | Modern type hints, pathlib maturity |
| Date Parsing | python-dateutil | 2.8+ | Industry standard, fuzzy parsing |
| CLI Framework | argparse | built-in | Standard library, sufficient for needs |
| CLI Enhancement | rich | 13.0+ | Optional: colored output, tables, progress |
| Testing | pytest | 7.0+ | De facto standard, excellent fixtures |
| Coverage | pytest-cov | 4.0+ | Integrates with pytest seamlessly |
| Type Checking | mypy | 1.0+ | Strict type safety enforcement |
| Linting | ruff | 0.1+ | Fast, comprehensive Python linter |
| Formatting | black | 23.0+ | Opinionated, consistent formatting |
| Pre-commit | pre-commit | 3.0+ | Enforce quality gates before commit |

---

## Open Questions Resolved

1. ✅ **Multiple dates in filename** → Use chronologically earliest date
2. ✅ **Ambiguous date formats** → ISO 8601 preference via dayfirst=False
3. ✅ **Date parsing library** → python-dateutil with fuzzy parsing
4. ✅ **Already formatted files** → Skip with regex match `^\d{8}_`
5. ✅ **Progress indication** → Detailed per-file output
6. ✅ **Conflict resolution** → Append incremental suffix (_2, _3, ...)
7. ✅ **Cross-platform support** → pathlib for all file operations
8. ✅ **Testing approach** → pytest with temp directories, 80%+ coverage

---

## Next Steps

Phase 0 research complete. Proceeding to Phase 1:
- Generate data-model.md with entity definitions
- Create CLI interface contract
- Write quickstart.md for users
- Update agent context with Python technologies
