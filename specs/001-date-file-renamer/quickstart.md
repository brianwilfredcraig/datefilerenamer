# Quickstart Guide: Date-Based File Renamer

**Version**: 1.0.0  
**Last Updated**: 2025-11-20

## What is Date-Based File Renamer?

A command-line tool that standardizes date formats in filenames by automatically detecting dates in various formats and renaming files to a consistent `YYYYMMDD_filename` format.

**Benefits**:
- ✅ Files sort chronologically by name
- ✅ Consistent naming across all your documents
- ✅ Handles 20+ date formats automatically
- ✅ Preview mode lets you review before making changes
- ✅ Safe: never overwrites existing files

---

## Installation

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Install from Source

```bash
# Clone the repository
git clone https://github.com/your-org/date-renamer.git
cd date-renamer

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

### Verify Installation

```bash
date-renamer --version
# Should output: date-renamer 1.0.0
```

---

## Basic Usage

### 1. Preview Changes (Recommended First Step)

Always start by previewing what will change:

```bash
date-renamer /path/to/your/folder --preview
```

**Example Output**:
```
Preview mode - no files will be renamed

Files to be renamed:
╭──────────────────────────────────┬────────────────────────────────╮
│ Current Name                     │ Proposed Name                  │
├──────────────────────────────────┼────────────────────────────────┤
│ report_12-31-2024.pdf           │ 20241231_report.pdf            │
│ data_2024.01.15.csv             │ 20240115_data.csv              │
│ notes_Jan_5_2024.txt            │ 20240105_notes.txt             │
╰──────────────────────────────────┴────────────────────────────────╯

Run without --preview to execute renames
```

### 2. Execute Renames

Once you've reviewed the preview, execute the renames:

```bash
date-renamer /path/to/your/folder
```

**Example Output**:
```
[PROCESSING] report_12-31-2024.pdf → 20241231_report.pdf
[PROCESSING] data_2024.01.15.csv → 20240115_data.csv
[PROCESSING] notes_Jan_5_2024.txt → 20240105_notes.txt
[SKIP] 20241120_existing.pdf (already formatted)
[SKIP] readme.txt (no date found)

Summary:
  Total files: 5
  Renamed: 3
  Skipped: 2 (1 already formatted, 1 no date)
  Errors: 0
  
Completed in 0.5 seconds
```

---

## Common Scenarios

### Rename Files in Current Directory

```bash
date-renamer .
```

### Process All Subfolders

Use `--recursive` to process entire folder trees:

```bash
date-renamer /documents --recursive --preview
```

This will:
- Scan all subfolders
- Show what would change throughout the tree
- Maintain the folder structure

### Quiet Mode (Only Show Summary)

If you don't need per-file output:

```bash
date-renamer /photos --quiet
```

**Output**:
```
Summary:
  Total files: 523
  Renamed: 498
  Skipped: 25
  Errors: 0
```

---

## Supported Date Formats

The tool automatically detects and parses these date formats:

| Format | Example | Result |
|--------|---------|--------|
| ISO 8601 | `report_2024-11-20.pdf` | `20241120_report.pdf` |
| Compact | `data_20241120.csv` | `20241120_data.csv` |
| US Format | `notes_12-31-2024.txt` | `20241231_notes.txt` |
| European Format | `file_31-12-2024.doc` | `20241231_file.doc` |
| Dotted | `photo_2024.01.15.jpg` | `20240115_photo.jpg` |
| Month Names | `report_Jan_5_2024.pdf` | `20240105_report.pdf` |
| Full Month | `data_January_5_2024.csv` | `20240105_data.csv` |

### Multiple Dates

If a filename contains multiple dates, the **earliest** date is used:

```
report_2024-01-15_edited_2024-03-20.pdf
→ 20240115_report_edited.pdf
```

### Already Formatted Files

Files already in `YYYYMMDD_filename` format are skipped:

```
20241120_report.pdf → [SKIP] (already formatted)
```

---

## What Gets Renamed?

### ✅ Renamed
- Files with detectable dates in their names
- Files not already in `YYYYMMDD_` format
- Files you have permission to modify

### ⏭️ Skipped
- Files without dates in their names
- Files already in `YYYYMMDD_filename` format
- Hidden files (processed but may be skipped if inaccessible)
- Locked files (currently open in another program)

### ❌ Errors (Not Renamed)
- Files without write permissions
- Files where rename would exceed 255 character limit
- Files in protected system directories

---

## Handling Special Cases

### Filename Conflicts

If renaming would create a duplicate name, a numeric suffix is added:

```
Original files:
- report_2024-11-20.pdf
- 20241120_report.pdf (already exists)

After rename:
- 20241120_report.pdf (unchanged)
- 20241120_report_2.pdf (suffix added)
```

### Ambiguous Dates

When the date format is ambiguous (MM-DD vs DD-MM), ISO 8601 ordering is preferred:

```
file_05-03-2024.txt
→ 20240503_file.txt (interpreted as YYYY-MM-DD, so March 5th)
```

### Invalid Dates

Date-like patterns that aren't valid dates are ignored:

```
file_2024-13-45.txt → [SKIP] (no valid date found)
```

---

## Troubleshooting

### "Permission denied" Error

**Problem**: You don't have write permissions for the folder or files.

**Solution**:
- Check folder permissions
- On Unix/Mac: `chmod u+w /path/to/folder`
- On Windows: Right-click → Properties → Security → Edit permissions

### "Folder does not exist" Error

**Problem**: The specified path is invalid or inaccessible.

**Solution**:
- Verify the path is correct
- Use absolute paths if relative paths aren't working
- Check for typos in the folder name

### No Files Renamed

**Problem**: All files are being skipped.

**Possible causes**:
1. Files don't contain dates → Check if dates are in recognizable formats
2. Files already formatted → Already in `YYYYMMDD_` format
3. Permission issues → Check write permissions

**Solution**: Run with `--preview` to see why files are being skipped

### Files Still Processing After Long Time

**Problem**: Application seems stuck on large folders.

**Solution**:
- For folders with 10,000+ files, processing may take a few minutes
- Press Ctrl+C to safely cancel
- Use `--preview` first to estimate scope

---

## Command Reference

### Full Syntax

```bash
date-renamer <folder_path> [options]
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `--preview` | `-p` | Preview changes without executing |
| `--recursive` | `-r` | Process subdirectories |
| `--verbose` | `-v` | Show detailed output (default) |
| `--quiet` | `-q` | Only show summary |
| `--help` | `-h` | Show help message |
| `--version` | | Show version number |

### Examples

```bash
# Preview changes in current folder
date-renamer . --preview

# Rename files in specific folder
date-renamer /home/user/documents

# Process entire folder tree
date-renamer /projects --recursive

# Quiet mode for batch operations
date-renamer /archive --recursive --quiet

# Get help
date-renamer --help
```

---

## Best Practices

### 1. Always Preview First

```bash
# GOOD: Preview before executing
date-renamer /documents --preview
date-renamer /documents

# RISKY: Executing without preview
date-renamer /documents
```

### 2. Start Small

Test on a small folder before processing large directory trees:

```bash
# Test on a single folder first
date-renamer /documents/test-folder --preview

# Once confident, process everything
date-renamer /documents --recursive
```

### 3. Backup Important Files

For critical documents, create a backup first:

```bash
# Backup before renaming
cp -r /important-docs /important-docs-backup
date-renamer /important-docs --preview
date-renamer /important-docs
```

### 4. Use Quiet Mode for Batch Operations

For large folders, quiet mode reduces output clutter:

```bash
date-renamer /archive --recursive --quiet
```

---

## Getting Help

### In-App Help

```bash
date-renamer --help
```

### Report Issues

If you encounter a bug or have a feature request:
1. Check existing issues on GitHub
2. Create a new issue with:
   - Your command
   - Expected behavior
   - Actual behavior
   - Example filenames (if applicable)

### Feature Requests

We welcome suggestions! Common requests:
- Additional date format support
- Undo functionality
- Custom output format preferences

---

## Performance Expectations

| Folder Size | Expected Time |
|-------------|---------------|
| 100 files | < 1 second |
| 1,000 files | < 5 seconds |
| 10,000 files | < 30 seconds |
| 100,000 files | < 5 minutes |

*Note: Actual performance depends on disk speed and date pattern complexity*

---

## Safety Features

1. **No data loss**: Files are never deleted, only renamed
2. **Conflict detection**: Duplicate names automatically resolved
3. **Atomic operations**: Each rename completes fully or not at all
4. **Preview mode**: Review all changes before executing
5. **Error recovery**: Failures on one file don't stop processing others
6. **Detailed logging**: All operations are logged for audit trail

---

## What's Next?

Once you're comfortable with basic usage:

1. **Automate workflows**: Add to shell scripts for batch processing
2. **Integrate with tools**: Use as part of file organization pipelines
3. **Custom patterns**: Request support for specific date formats you use

---

## Quick Start Checklist

- [ ] Python 3.11+ installed
- [ ] date-renamer installed (`pip install -e .`)
- [ ] Verify installation (`date-renamer --version`)
- [ ] Test with `--preview` on a small folder
- [ ] Review the proposed changes
- [ ] Execute rename if everything looks good
- [ ] Check results and summary

---

**Need more help?** Run `date-renamer --help` or check the full documentation in the repository.
