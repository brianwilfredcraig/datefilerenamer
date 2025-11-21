# Data Model: Date-Based File Renamer

**Phase**: 1 - Design & Contracts  
**Date**: 2025-11-20  
**Purpose**: Define entities, relationships, and state models for the date file renamer

## Core Entities

### FileItem

Represents a single file to be processed with its metadata and processing status.

**Attributes**:
- `path: Path` - Absolute path to the file
- `original_name: str` - Original filename (with extension)
- `detected_dates: list[datetime]` - All dates found in filename (chronologically sorted)
- `selected_date: datetime | None` - The date chosen for renaming (earliest, if any)
- `proposed_name: str | None` - Proposed new filename (YYYYMMDD_xxx format)
- `status: FileStatus` - Processing status (enum)
- `error_message: str | None` - Error description if status is ERROR

**Methods**:
```python
@property
def needs_rename(self) -> bool:
    """Returns True if file has a date and isn't already formatted."""
    
@property
def is_already_formatted(self) -> bool:
    """Returns True if filename starts with YYYYMMDD_ pattern."""
    
def generate_proposed_name(self) -> str:
    """Generate new filename: YYYYMMDD_<original_without_date>.<ext>"""
```

**Validation Rules**:
- `path` must exist and be a file (not directory)
- `selected_date` must be from `detected_dates` (earliest)
- `proposed_name` length must not exceed 255 characters
- If `status` is ERROR, `error_message` must be set

**State Transitions**:
```
PENDING → ANALYZING → {NEEDS_RENAME, SKIP_NO_DATE, SKIP_ALREADY_FORMATTED}
NEEDS_RENAME → {RENAMED, ERROR}
SKIP_* → (terminal states)
ERROR → (terminal state)
```

---

### DatePattern

Represents a date format pattern that can be detected in filenames.

**Attributes**:
- `pattern: str` - Regex pattern for matching
- `format_name: str` - Human-readable name (e.g., "ISO 8601", "US Format")
- `priority: int` - Matching priority (lower = higher priority)
- `requires_validation: bool` - Whether matched string needs date validation

**Predefined Patterns** (from research.md):
```python
PATTERNS = [
    DatePattern(r'^\d{8}_', "Already Formatted", priority=0, requires_validation=False),
    DatePattern(r'\d{4}-\d{2}-\d{2}', "ISO 8601", priority=1, requires_validation=True),
    DatePattern(r'\d{8}', "Compact YYYYMMDD", priority=2, requires_validation=True),
    DatePattern(r'\d{2}-\d{2}-\d{4}', "Dashed MM-DD-YYYY", priority=3, requires_validation=True),
    DatePattern(r'[A-Za-z]{3,}\s+\d{1,2},?\s+\d{4}', "Month Day, Year", priority=4, requires_validation=True),
]
```

**Methods**:
```python
def match(self, text: str) -> list[str]:
    """Find all matches of this pattern in text."""
    
def validate_match(self, match_str: str) -> datetime | None:
    """Validate that matched string represents a real date."""
```

---

### RenameOperation

Represents a single file rename action with metadata for logging and rollback.

**Attributes**:
- `file_item: FileItem` - The file being renamed
- `source_path: Path` - Original file path
- `target_path: Path` - Destination file path (after conflict resolution)
- `timestamp: datetime` - When operation was performed
- `success: bool` - Whether rename succeeded
- `error: Exception | None` - Exception if operation failed
- `dry_run: bool` - Whether this was a preview (no actual rename)

**Methods**:
```python
def execute(self) -> bool:
    """Perform the actual file rename. Returns success status."""
    
def validate_preconditions(self) -> list[str]:
    """Check if rename is safe. Returns list of blocking issues."""
    
@property
def log_message(self) -> str:
    """Format operation for logging output."""
```

**Validation Rules**:
- `source_path` must exist
- `target_path` must not exist (or be same as source after conflict resolution)
- User must have write permissions for parent directory
- Filename length must not exceed OS limits

**State Machine**:
```
CREATED → VALIDATED → {EXECUTED_SUCCESS, EXECUTED_FAILURE, SKIPPED}
```

---

### FolderScanResult

Represents the complete results of scanning a folder for files to rename.

**Attributes**:
- `folder_path: Path` - Root folder that was scanned
- `total_files: int` - Total files found
- `files_with_dates: list[FileItem]` - Files containing detectable dates
- `files_without_dates: list[FileItem]` - Files with no dates
- `already_formatted: list[FileItem]` - Files already in YYYYMMDD_ format
- `errors: list[tuple[Path, str]]` - Files that couldn't be processed with error messages
- `scan_duration: float` - Time taken to scan (seconds)
- `recursive: bool` - Whether scan was recursive

**Methods**:
```python
@property
def files_to_rename(self) -> list[FileItem]:
    """Returns files that need renaming (excluding already formatted)."""
    
@property
def summary(self) -> dict:
    """Returns statistics for display: counts by status."""
    
def generate_preview_table(self) -> str:
    """Format results as table for preview mode display."""
```

**Statistics Properties**:
```python
@property
def rename_count(self) -> int:
    """Count of files that will be renamed."""

@property
def skip_count(self) -> int:
    """Count of files skipped (no date + already formatted)."""

@property
def error_count(self) -> int:
    """Count of files with errors."""
```

---

## Enumerations

### FileStatus

Processing status for a FileItem.

```python
from enum import Enum

class FileStatus(Enum):
    PENDING = "pending"                      # Not yet analyzed
    ANALYZING = "analyzing"                  # Currently being processed
    NEEDS_RENAME = "needs_rename"           # Has date, will be renamed
    SKIP_NO_DATE = "skip_no_date"           # No date found
    SKIP_ALREADY_FORMATTED = "skip_already" # Already in YYYYMMDD_ format
    RENAMED = "renamed"                      # Successfully renamed
    ERROR = "error"                          # Error occurred
```

---

## Relationships

```
FolderScanResult
  ├── contains many FileItem (files_with_dates)
  ├── contains many FileItem (files_without_dates)
  └── contains many FileItem (already_formatted)

FileItem
  ├── has many datetime (detected_dates)
  └── has one datetime or None (selected_date)

RenameOperation
  └── references one FileItem

DatePattern
  └── used by FileItem for date detection
```

---

## Data Flow

### 1. Folder Scanning Phase

```
Input: folder_path, recursive flag
↓
Scan folder (pathlib.iterdir or rglob)
↓
For each file:
  Create FileItem(path, status=PENDING)
↓
Output: FolderScanResult with all FileItem objects
```

### 2. Date Detection Phase

```
For each FileItem in FolderScanResult:
  ↓
  Check if already formatted (regex ^\d{8}_)
  ├─ Yes → status = SKIP_ALREADY_FORMATTED
  └─ No → Continue
      ↓
      Apply DatePattern matching
      ↓
      Validate matches with dateutil.parser
      ↓
      Sort dates chronologically
      ├─ Found dates → select earliest, status = NEEDS_RENAME
      └─ No dates → status = SKIP_NO_DATE
```

### 3. Rename Preparation Phase

```
For each FileItem with status = NEEDS_RENAME:
  ↓
  Generate proposed_name (YYYYMMDD_<original_without_date>)
  ↓
  Check filename length (<= 255)
  ├─ Too long → status = ERROR
  └─ OK → Create RenameOperation
      ↓
      Check for conflicts (target exists?)
      ├─ Conflict → Resolve with suffix (_2, _3, ...)
      └─ No conflict → Proceed
```

### 4. Execution Phase

```
For each RenameOperation:
  ↓
  If dry_run mode:
    ├─ Log preview
    └─ Skip actual rename
  ↓
  If execute mode:
    ├─ Validate preconditions
    ├─ Perform rename (Path.rename)
    ├─ Update FileItem status
    └─ Log result
```

---

## Example Data Instances

### FileItem Example
```python
FileItem(
    path=Path("/home/user/docs/report_2024-01-15_final.pdf"),
    original_name="report_2024-01-15_final.pdf",
    detected_dates=[
        datetime(2024, 1, 15)
    ],
    selected_date=datetime(2024, 1, 15),
    proposed_name="20240115_report_final.pdf",
    status=FileStatus.NEEDS_RENAME,
    error_message=None
)
```

### RenameOperation Example
```python
RenameOperation(
    file_item=<FileItem above>,
    source_path=Path("/home/user/docs/report_2024-01-15_final.pdf"),
    target_path=Path("/home/user/docs/20240115_report_final.pdf"),
    timestamp=datetime(2025, 11, 20, 14, 30, 0),
    success=True,
    error=None,
    dry_run=False
)
```

### FolderScanResult Example
```python
FolderScanResult(
    folder_path=Path("/home/user/docs"),
    total_files=150,
    files_with_dates=[<142 FileItem objects>],
    files_without_dates=[<5 FileItem objects>],
    already_formatted=[<2 FileItem objects>],
    errors=[
        (Path("/home/user/docs/locked.pdf"), "Permission denied")
    ],
    scan_duration=0.123,
    recursive=False
)
```

---

## Validation Summary

### FileItem Invariants
1. If `selected_date` is set, it must be the earliest in `detected_dates`
2. If `status` is `NEEDS_RENAME`, `proposed_name` must be set
3. If `status` is `ERROR`, `error_message` must be set
4. `proposed_name` length ≤ 255 characters

### RenameOperation Invariants
1. `source_path` must exist before execution
2. `target_path` must not exist (after conflict resolution)
3. If `success` is False, `error` must be set
4. If `dry_run` is True, file system must remain unchanged

### FolderScanResult Invariants
1. `total_files` = len(files_with_dates) + len(files_without_dates) + len(already_formatted) + len(errors)
2. No FileItem appears in multiple lists
3. All FileItem objects have valid `path` attributes

---

## Performance Considerations

### Memory Efficiency
- **FileItem**: ~500 bytes per instance
- **Expected scale**: 10,000 files = ~5MB memory
- **Strategy**: Process in batches if needed, but not required for target scale

### Date Detection Optimization
- **Already formatted check**: Fast regex, O(1)
- **Date pattern matching**: Multiple regex passes, O(n) where n = filename length
- **Validation**: dateutil.parser is fast for valid dates, may be slow for complex fuzzy matching
- **Optimization**: Check already-formatted first to skip expensive parsing

### File Operations
- **Scanning**: pathlib.iterdir() is efficient, O(n) where n = file count
- **Renaming**: Path.rename() is atomic and fast, O(1)
- **Conflict checking**: Path.exists() is fast, O(1)

---

## Next Phase

Data model complete. Proceeding to:
- Create CLI interface contract (contracts/cli-interface.md)
- Write quickstart guide (quickstart.md)
- Update agent context with Python/dateutil
