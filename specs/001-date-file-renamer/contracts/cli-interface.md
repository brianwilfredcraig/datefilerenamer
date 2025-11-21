# CLI Interface Contract

**Version**: 1.0.0  
**Date**: 2025-11-20  
**Purpose**: Define the command-line interface contract for the date-based file renamer

## Command Syntax

```bash
date-renamer <folder_path> [options]
```

Or as Python module:
```bash
python -m date_renamer <folder_path> [options]
```

---

## Arguments

### Positional Arguments

#### `folder_path`
- **Type**: string (path to directory)
- **Required**: Yes
- **Description**: Path to folder containing files to rename
- **Validation**: Must be a valid directory path
- **Examples**:
  - `date-renamer /home/user/documents`
  - `date-renamer C:\Users\Me\Photos`
  - `date-renamer ./reports`

---

## Options

### `--preview` / `-p`
- **Type**: Flag (boolean)
- **Default**: False
- **Description**: Preview mode - show proposed changes without executing renames
- **Behavior**: 
  - Display table of current → proposed filenames
  - No files are actually renamed
  - Exit code 0 if no errors detected
- **Example**: `date-renamer /docs --preview`

### `--recursive` / `-r`
- **Type**: Flag (boolean)
- **Default**: False
- **Description**: Process subdirectories recursively
- **Behavior**:
  - Scan all subdirectories in folder tree
  - Rename files at all levels
  - Maintain directory structure
- **Example**: `date-renamer /docs --recursive`

### `--verbose` / `-v`
- **Type**: Flag (boolean)
- **Default**: True (detailed per-file output)
- **Description**: Show detailed output for each file processed
- **Behavior**:
  - Display each filename as it's processed
  - Show skip reasons and errors per file
  - Enabled by default per spec requirement
- **Example**: `date-renamer /docs --verbose`

### `--quiet` / `-q`
- **Type**: Flag (boolean)
- **Default**: False
- **Description**: Suppress per-file output, show only summary
- **Behavior**:
  - No output during processing
  - Display summary at end only
  - Mutually exclusive with `--verbose`
- **Example**: `date-renamer /docs --quiet`

### `--help` / `-h`
- **Type**: Flag (boolean)
- **Description**: Display comprehensive help documentation
- **Behavior**:
  - Show all arguments and options
  - Include usage examples
  - Describe output format
  - Exit after displaying help
- **Example**: `date-renamer --help`

### `--version`
- **Type**: Flag (boolean)
- **Description**: Display application version
- **Behavior**: Print version string and exit
- **Example**: `date-renamer --version`
- **Output**: `date-renamer 1.0.0`

---

## Output Format

### Normal Mode (--verbose, default)

```
Processing folder: /home/user/documents
Scanning files...

[PROCESSING] report_2024-01-15.pdf → 20240115_report.pdf
[PROCESSING] data_12-31-2024.csv → 20241231_data.csv
[SKIP] 20241120_notes.txt (already formatted)
[SKIP] readme.txt (no date found)
[ERROR] locked_file.pdf (Permission denied - file is locked)

Summary:
  Total files: 150
  Renamed: 142
  Skipped: 7 (2 already formatted, 5 no date)
  Errors: 1
  
Completed in 2.3 seconds
```

### Preview Mode (--preview)

```
Preview mode - no files will be renamed

Processing folder: /home/user/documents

Files to be renamed:
╭──────────────────────────────────┬────────────────────────────────╮
│ Current Name                     │ Proposed Name                  │
├──────────────────────────────────┼────────────────────────────────┤
│ report_2024-01-15.pdf           │ 20240115_report.pdf            │
│ data_12-31-2024.csv             │ 20241231_data.csv              │
│ meeting-notes-2024-11-20.docx   │ 20241120_meeting-notes.docx    │
╰──────────────────────────────────┴────────────────────────────────╯

Files to be skipped:
  - 20241120_notes.txt (already formatted)
  - readme.txt (no date found)

Run without --preview to execute renames
```

### Quiet Mode (--quiet)

```
Summary:
  Total files: 150
  Renamed: 142
  Skipped: 7
  Errors: 1
```

---

## Exit Codes

| Code | Meaning | When Used |
|------|---------|-----------|
| 0 | Success | All operations completed successfully (or preview completed) |
| 1 | General Error | Invalid arguments, folder not found, or unexpected error |
| 2 | Partial Success | Some files renamed, but errors occurred for others |
| 3 | Permission Error | No read/write permissions for specified folder |

---

## Error Messages

### Format
```
ERROR: <description> - <suggested action>
```

### Examples

**Invalid Folder**:
```
ERROR: Folder '/invalid/path' does not exist - Please provide a valid directory path
Exit code: 1
```

**Permission Denied**:
```
ERROR: Permission denied for folder '/protected' - Check folder permissions or run with appropriate privileges
Exit code: 3
```

**No Files Found**:
```
WARNING: No files found in folder '/empty' - Folder is empty or contains only subdirectories
Exit code: 0
```

**Conflicting Options**:
```
ERROR: Cannot use --verbose and --quiet together - Choose one output mode
Exit code: 1
```

---

## Behavior Contracts

### Date Detection Rules (from spec clarifications)

1. **Multiple dates in filename**: Use chronologically earliest date
   ```
   report_2024-01-15_edited_2024-03-20.pdf → 20240115_report_edited.pdf
   ```

2. **Already formatted files**: Skip files starting with `YYYYMMDD_` pattern
   ```
   20241120_report.pdf → [SKIP] (already formatted)
   ```

3. **Ambiguous date formats**: Apply ISO 8601 ordering preference
   ```
   file_05-03-2024.txt → 20240503_file.txt (interpreted as YYYY-MM-DD)
   ```

4. **No date found**: Skip file, leave unchanged
   ```
   readme.txt → [SKIP] (no date found)
   ```

### File Operations

1. **Conflict resolution**: Append incremental suffix
   ```
   If 20241120_report.pdf exists:
   report_2024-11-20.pdf → 20241120_report_2.pdf
   ```

2. **Filename length validation**: Skip if > 255 characters
   ```
   ERROR: Proposed filename exceeds 255 characters - Filename too long after rename
   ```

3. **Locked files**: Skip with error, continue processing
   ```
   [ERROR] locked.pdf (File is in use - close file and try again)
   ```

4. **Atomic operations**: Each rename is atomic, no partial states

### Progress Reporting

1. **Default behavior**: Show each file as processed (verbose)
2. **Streaming output**: Display immediately, don't buffer
3. **Summary always shown**: Even in quiet mode
4. **Timestamp in summary**: Duration of operation

---

## Examples

### Basic Usage
```bash
# Rename files in current directory
date-renamer .

# Rename files in specific folder
date-renamer /home/user/photos
```

### Preview Before Executing
```bash
# See what would change without making changes
date-renamer /documents --preview
```

### Recursive Processing
```bash
# Process all subfolders
date-renamer /projects --recursive
```

### Combined Options
```bash
# Preview recursive operation with detailed output
date-renamer /archive --preview --recursive --verbose

# Execute recursive rename quietly
date-renamer /archive --recursive --quiet
```

---

## Testing Contract

### CLI Argument Tests

Test that CLI correctly parses and validates arguments:

```python
def test_cli_requires_folder_path():
    """Running without folder path should show error."""
    result = run_cli([])
    assert result.exit_code == 1
    assert "folder_path is required" in result.stderr

def test_cli_validates_folder_exists():
    """Invalid folder path should show error."""
    result = run_cli(["/nonexistent"])
    assert result.exit_code == 1
    assert "does not exist" in result.stderr

def test_cli_preview_flag():
    """Preview flag should enable dry-run mode."""
    result = run_cli(["/temp", "--preview"])
    assert "Preview mode" in result.stdout
    assert result.exit_code == 0
```

### Output Format Tests

Test that output matches expected format:

```python
def test_verbose_output_format(temp_folder_with_files):
    """Verbose output should show each file."""
    result = run_cli([temp_folder, "--verbose"])
    assert "[PROCESSING]" in result.stdout
    assert "→" in result.stdout  # Arrow between old and new names
    assert "Summary:" in result.stdout

def test_quiet_output_format(temp_folder_with_files):
    """Quiet output should show only summary."""
    result = run_cli([temp_folder, "--quiet"])
    assert "[PROCESSING]" not in result.stdout
    assert "Summary:" in result.stdout
```

### Error Message Tests

Test that errors are formatted correctly:

```python
def test_error_message_format():
    """Error messages should follow format: ERROR: <description> - <action>."""
    result = run_cli(["/invalid/path"])
    assert result.stderr.startswith("ERROR:")
    assert " - " in result.stderr  # Contains suggested action
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-11-20 | Initial contract definition |

---

## Compliance Checklist

- [x] All arguments documented with types and defaults
- [x] Output format clearly specified
- [x] Error messages follow consistent format
- [x] Exit codes defined for all scenarios
- [x] Examples provided for common use cases
- [x] Behavior contracts specify edge case handling
- [x] Testing contract defines expected test coverage
