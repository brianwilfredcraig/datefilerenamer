# Feature Specification: Date-Based File Renamer

**Feature Branch**: `001-date-file-renamer`  
**Created**: 2025-11-20  
**Status**: Draft  
**Input**: User description: "Build an application that can process all the files in a folder, read their filenames and if the filename contains a date rename the file with format YYYYMMDD_filename"

## Clarifications

### Session 2025-11-20

- Q: When a filename contains multiple dates (e.g., `report_2024-01-15_edited_2024-03-20.pdf`), which date should be used for the YYYYMMDD prefix? → A: Use the chronologically earliest date found
- Q: For ambiguous date formats where MM/DD vs DD/MM cannot be determined (e.g., `file_05-03-2024.txt`), how should the system interpret the date? → A: Use ISO 8601 preference (YYYY-MM-DD ordering rules)
- Q: For "handle date in any format" requirement, which Python date parsing approach should be used? → A: Use dateutil.parser library with format hints
- Q: When a file already has the YYYYMMDD prefix format (e.g., `20241120_report.pdf`), what should happen? → A: Skip the file - it's already in the correct format (log as "already formatted")
- Q: For progress indication on large folders (FR-015), what level of detail should be provided? → A: Detailed per-file output: show each filename as it's processed

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Process Single Folder (Priority: P1)

A user needs to standardize date formats in filenames within a single folder. They point the application at a folder containing files with various date formats in their names (e.g., `report_12-31-2024.pdf`, `data_2024.01.15.csv`, `notes_Jan_5_2024.txt`), and the application renames them to a consistent `YYYYMMDD_filename` format (e.g., `20241231_report.pdf`, `20240115_data.csv`, `20240105_notes.txt`).

**Why this priority**: This is the core functionality that delivers immediate value. Users can organize and sort their files by date more easily with a standardized naming convention.

**Independent Test**: Can be fully tested by creating a test folder with sample files containing various date formats, running the application, and verifying files are renamed correctly with YYYYMMDD prefix.

**Acceptance Scenarios**:

1. **Given** a folder with file `report_12-31-2024.pdf`, **When** application processes the folder, **Then** file is renamed to `20241231_report.pdf`
2. **Given** a folder with file `data_2024.01.15.csv`, **When** application processes the folder, **Then** file is renamed to `20240115_data.csv`
3. **Given** a folder with file `notes_Jan_5_2024.txt`, **When** application processes the folder, **Then** file is renamed to `20240105_notes.txt`
4. **Given** a folder with file `meeting-notes-2024-11-20.docx`, **When** application processes the folder, **Then** file is renamed to `20241120_meeting-notes.docx`
5. **Given** a folder with file `nodates.txt` (no date in filename), **When** application processes the folder, **Then** file is unchanged
6. **Given** a folder with file `report_2024-01-15_edited_2024-03-20.pdf` (multiple dates), **When** application processes the folder, **Then** file is renamed to `20240115_report_edited.pdf` (earliest date used)
7. **Given** a folder with file `20241120_report.pdf` (already in YYYYMMDD format), **When** application processes the folder, **Then** file is unchanged and logged as "already formatted"

---

### User Story 2 - Preview Before Rename (Priority: P2)

A user wants to see what changes will be made before actually renaming files. The application displays a preview showing the current filename and the proposed new filename for each file that will be renamed, allowing the user to review and confirm before executing the rename operation.

**Why this priority**: Prevents accidental data loss or unwanted renames. Users gain confidence and control over the operation, especially when processing important files.

**Independent Test**: Can be tested by running the application in preview mode on a test folder and verifying that (1) a list of proposed changes is displayed, (2) no files are actually renamed until user confirms, and (3) user can cancel the operation.

**Acceptance Scenarios**:

1. **Given** a folder with files containing dates, **When** user runs application in preview mode, **Then** application displays a list of current and proposed filenames without making changes
2. **Given** preview mode showing proposed changes, **When** user confirms the operation, **Then** all files are renamed as previewed
3. **Given** preview mode showing proposed changes, **When** user cancels the operation, **Then** no files are renamed

---

### User Story 3 - Recursive Folder Processing (Priority: P3)

A user needs to process not just one folder, but all subfolders within a directory structure. The application can be configured to recursively traverse subdirectories and rename files with dates throughout the entire folder hierarchy.

**Why this priority**: Valuable for users with organized folder structures who want to standardize dates across multiple folders at once. This is an enhancement that extends the core functionality but isn't essential for the MVP.

**Independent Test**: Can be tested by creating a folder structure with multiple levels of subdirectories containing files with dates, running the application in recursive mode, and verifying files at all levels are renamed correctly.

**Acceptance Scenarios**:

1. **Given** a parent folder with subfolders containing files with dates, **When** application runs in recursive mode, **Then** files in all subdirectories are renamed with YYYYMMDD format
2. **Given** recursive processing option disabled, **When** application processes a folder with subfolders, **Then** only files in the target folder are renamed, subdirectories are ignored

---

### User Story 4 - Conflict Resolution (Priority: P4)

When renaming would create a duplicate filename (e.g., two files with different dates both becoming `20241120_report.pdf`), the application detects the conflict and handles it gracefully by appending a numeric suffix (e.g., `20241120_report.pdf`, `20241120_report_2.pdf`).

**Why this priority**: Important for data integrity but less likely to occur in typical use. Can be added after core functionality is proven.

**Independent Test**: Can be tested by creating files that would result in identical names after renaming and verifying the application handles conflicts without data loss.

**Acceptance Scenarios**:

1. **Given** files `report_2024-11-20.pdf` and `20241120_report.pdf` already exists, **When** application renames the first file, **Then** it becomes `20241120_report_2.pdf`
2. **Given** multiple files that would create naming conflicts, **When** application processes them, **Then** each gets a unique numeric suffix in sequence

---

### Edge Cases

- **Multiple dates in filename**: System uses the chronologically earliest date (e.g., `report_2024-01-15_edited_2024-03-20.pdf` → `20240115_report_edited.pdf`)
- **Already formatted files**: Files starting with YYYYMMDD_ format are skipped and logged as "already formatted"
- **Ambiguous date formats**: When MM/DD vs DD/MM cannot be determined, ISO 8601 ordering preference is applied
- **Invalid date formats**: Date-like patterns that don't represent valid dates (e.g., `file_2024-13-45.txt`) are ignored, file remains unchanged
- **Maximum filename length**: If renamed file would exceed OS limits (255 chars on most systems), operation is skipped with descriptive error
- **Locked or open files**: Files currently in use are skipped with error message, processing continues with remaining files
- **Insufficient permissions**: Files/folders without write permission are skipped with permission error, user is notified
- **Special characters**: Special characters in remaining filename after date extraction are preserved as-is (unless invalid for OS)
- **Hidden/system files**: Processed the same as regular files unless OS restrictions prevent access
- **Locale-specific formats**: Handled by dateutil.parser library with ISO 8601 preference for ambiguous cases
- **Symbolic links**: Symbolic links to files are followed and processed; circular symbolic links prevented by tracking visited inodes to avoid infinite loops
- **Zero-byte files**: Empty files are processed like regular files (dates detected in filename only, not content)
- **Optional rich library**: Enhanced table output uses rich library if available; gracefully falls back to plain text formatting if not installed

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST scan a specified folder and identify all files within it
- **FR-002**: System MUST detect date patterns in filenames using dateutil.parser library with format hints, supporting common formats including:
  - ISO format: YYYY-MM-DD, YYYY.MM.DD, YYYYMMDD (preferred for ambiguous cases)
  - US format: MM/DD/YYYY, MM-DD-YYYY
  - European format: DD/MM/YYYY, DD-MM-YYYY
  - Month names: Jan/January, Feb/February, etc. with day and year
  - Partial formats: YYYY-MM, MM-YYYY
  - Ambiguous formats resolved using ISO 8601 ordering preference
- **FR-003**: System MUST extract the date from the filename and validate it as a real date
- **FR-004**: System MUST rename files to format `YYYYMMDD_originalfilename` where the date portion is removed from the original filename
- **FR-005**: System MUST preserve file extensions during renaming
- **FR-006**: System MUST leave files without detectable dates unchanged
- **FR-007**: System MUST handle multiple date occurrences by using the chronologically earliest date found
- **FR-008**: System MUST provide clear error messages when files cannot be renamed
- **FR-009**: System MUST prevent data loss by detecting and handling filename conflicts
- **FR-010**: System MUST log all rename operations including original and new filenames
- **FR-011**: System MUST support a preview/dry-run mode that shows proposed changes without executing them
- **FR-012**: System MUST support recursive processing of subdirectories as an optional feature
- **FR-013**: System MUST handle files that are locked or inaccessible gracefully without crashing
- **FR-014**: System MUST validate user has write permissions before attempting renames
- **FR-015**: System MUST provide progress indication for large folder operations, displaying each filename as it is processed
- **FR-016**: System MUST skip files that already have YYYYMMDD_ prefix format and log them as "already formatted"

### Constitution Requirements *(mandatory - per `.specify/memory/constitution.md`)*

**Code Quality**: All code MUST have type annotations, explicit error handling, and pass static analysis with zero warnings. Max 50 lines per function.

**Testing Standards (NON-NEGOTIABLE)**: TDD mandatory - tests written before implementation. Minimum 80% code coverage (100% for critical paths). All test types required: unit, integration, contract.

**UX Consistency**: Command-line interface MUST provide clear, consistent output formatting. Error messages MUST be user-friendly and actionable. Help documentation MUST be comprehensive and accessible via `--help` flag.

**Performance**: File processing MUST handle folders with 10,000+ files efficiently using Python with dateutil.parser library. Individual file rename operations MUST complete within 50ms. Folder scanning MUST not block or freeze the interface. Progress output shows each file as processed.

### Key Entities

- **FileItem**: Represents a file to be processed, containing original path, detected date, proposed new filename, and rename status
- **DatePattern**: Represents a date format pattern that can be matched and extracted from filenames, with validation rules
- **RenameOperation**: Represents a single rename action with original path, new path, timestamp, success/failure status, and error message if applicable
- **FolderScanResult**: Represents the results of scanning a folder, containing list of files with dates, files without dates, errors encountered, and total counts

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can successfully rename files in a folder with 100+ files in under 10 seconds
- **SC-002**: System correctly detects and parses dates in at least 95% of common date format patterns
- **SC-003**: Zero data loss - no files are deleted, corrupted, or made inaccessible during rename operations
- **SC-004**: Users can understand and complete the rename operation on first use with only built-in help documentation
- **SC-005**: Preview mode accurately shows 100% of changes before execution
- **SC-006**: System handles folders with 10,000+ files without performance degradation or memory issues
- **SC-007**: Conflict resolution prevents filename collisions in 100% of cases
- **SC-008**: Error messages clearly identify the issue and suggest remediation in 95% of error scenarios

### Constitution Compliance Metrics *(mandatory)*

- **CC-001**: Test coverage ≥80% (Constitution: Testing Standards)
- **CC-002**: File rename operations complete within 50ms per file (Constitution: Performance Requirements)
- **CC-003**: Command-line interface responds immediately with no blocking operations (Constitution: Performance Requirements)
- **CC-004**: Help documentation comprehensive and accessible (Constitution: UX Consistency)
- **CC-005**: Static analysis passes with zero warnings (Constitution: Code Quality Standards)
- **CC-006**: All code reviewed and approved (Constitution: Quality Gates)

## Assumptions

- Files are stored on a local filesystem accessible by the application
- User has read and write permissions for target folders
- Filenames follow standard operating system conventions (Windows, macOS, Linux)
- Date patterns in filenames follow common conventions (no proprietary or unusual formats initially)
- Application will be implemented in Python as a command-line tool
- Python dateutil library will be used for robust date parsing
- Operation is synchronous - user waits for completion rather than background processing
- No requirement for undo/rollback functionality (could be added in future version)
- English language date formats (month names) are primary target; localization is out of scope for MVP
- ISO 8601 ordering preference applied when date format is ambiguous

## Out of Scope

- Graphical user interface (GUI) - command-line only for MVP
- Undo/rollback of rename operations
- Batch operation scheduling or automation
- Network or cloud storage support
- Modification of file contents (only filenames are changed)
- Date format conversion beyond standardization to YYYYMMDD
- Integration with file management systems or DAM tools
- Multi-language support for month names beyond English
- Operating system integration (context menu, drag-and-drop)
