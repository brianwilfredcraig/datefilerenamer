"""Data models for the date-based file renamer."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path


class FileStatus(Enum):
    """Status of a file during processing."""

    PENDING = "pending"
    ANALYZING = "analyzing"
    NEEDS_RENAME = "needs_rename"
    SKIP_NO_DATE = "skip_no_date"
    SKIP_ALREADY_FORMATTED = "skip_already_formatted"
    RENAMED = "renamed"
    ERROR = "error"


@dataclass
class DatePattern:
    """Represents a date format pattern that can be detected in filenames.
    
    Attributes:
        pattern: Regex pattern for matching
        format_name: Human-readable name (e.g., "ISO 8601", "US Format")
        priority: Matching priority (lower = higher priority)
        requires_validation: Whether matched string needs date validation
    """

    pattern: str
    format_name: str
    priority: int
    requires_validation: bool


@dataclass
class FileItem:
    """Represents a single file to be processed with its metadata and processing status.
    
    Attributes:
        path: Absolute path to the file
        original_name: Original filename (with extension)
        detected_dates: All dates found in filename (chronologically sorted)
        selected_date: The date chosen for renaming (earliest, if any)
        proposed_name: Proposed new filename (YYYYMMDD_xxx format)
        status: Processing status
        error_message: Error description if status is ERROR
    """

    path: Path
    original_name: str
    detected_dates: list[datetime] = field(default_factory=list)
    selected_date: datetime | None = None
    proposed_name: str | None = None
    status: FileStatus = FileStatus.PENDING
    error_message: str | None = None

    @property
    def needs_rename(self) -> bool:
        """Returns True if file has a date and isn't already formatted."""
        return (
            self.selected_date is not None
            and not self.is_already_formatted
            and self.status != FileStatus.ERROR
        )

    @property
    def is_already_formatted(self) -> bool:
        """Returns True if filename starts with YYYYMMDD_ pattern."""
        import re
        return bool(re.match(r'^\d{8}_', self.original_name))


@dataclass
class RenameOperation:
    """Represents a single file rename action with metadata.
    
    Attributes:
        file_item: The file being renamed
        source_path: Original file path
        target_path: Destination file path (after conflict resolution)
        timestamp: When operation was performed
        success: Whether rename succeeded
        error: Exception if operation failed
        dry_run: Whether this was a preview (no actual rename)
    """

    file_item: FileItem
    source_path: Path
    target_path: Path
    timestamp: datetime
    success: bool = False
    error: Exception | None = None
    dry_run: bool = False

    @property
    def log_message(self) -> str:
        """Format operation for logging output."""
        if self.success:
            return f"[PROCESSING] {self.source_path.name} → {self.target_path.name}"
        elif self.error:
            return f"[ERROR] {self.source_path.name} - {str(self.error)}"
        else:
            return f"[SKIP] {self.source_path.name}"


@dataclass
class FolderScanResult:
    """Represents the complete results of scanning a folder for files to rename.
    
    Attributes:
        folder_path: Root folder that was scanned
        total_files: Total files found
        files_with_dates: Files containing detectable dates
        files_without_dates: Files with no dates
        already_formatted: Files already in YYYYMMDD_ format
        errors: Files that couldn't be processed with error messages
        scan_duration: Time taken to scan (seconds)
        recursive: Whether scan was recursive
    """

    folder_path: Path
    total_files: int = 0
    files_with_dates: list[FileItem] = field(default_factory=list)
    files_without_dates: list[FileItem] = field(default_factory=list)
    already_formatted: list[FileItem] = field(default_factory=list)
    errors: list[tuple[Path, str]] = field(default_factory=list)
    scan_duration: float = 0.0
    recursive: bool = False

    @property
    def files_to_rename(self) -> list[FileItem]:
        """Returns files that need renaming (excluding already formatted)."""
        return [f for f in self.files_with_dates if f.needs_rename]

    @property
    def summary(self) -> dict[str, int]:
        """Returns statistics for display: counts by status."""
        return {
            "total": self.total_files,
            "with_dates": len(self.files_with_dates),
            "without_dates": len(self.files_without_dates),
            "already_formatted": len(self.already_formatted),
            "to_rename": len(self.files_to_rename),
            "errors": len(self.errors),
        }


# Custom exceptions
class DateRenamerError(Exception):
    """Base exception for date renamer errors."""
    pass


class InvalidDateFormat(DateRenamerError):
    """Raised when a date format cannot be parsed."""
    pass


class FileConflictError(DateRenamerError):
    """Raised when a filename conflict cannot be resolved."""
    pass


class PermissionDeniedError(DateRenamerError):
    """Raised when file permissions prevent an operation."""
    pass
