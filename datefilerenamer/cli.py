"""Command-line interface for date-based file renamer."""

import argparse
import sys
from pathlib import Path
from datetime import datetime

from datefilerenamer import __version__
from datefilerenamer.file_processor import FileProcessor
from datefilerenamer.logger import Logger, OutputLevel


def create_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser.
    
    Returns:
        Configured ArgumentParser
    """
    parser = argparse.ArgumentParser(
        prog="date-renamer",
        description="Standardize date formats in filenames to YYYYMMDD_filename format",
        epilog="Example: date-renamer /path/to/folder --preview",
    )
    
    parser.add_argument(
        "folder_path",
        type=str,
        help="Path to folder containing files to rename",
    )
    
    parser.add_argument(
        "--preview",
        "-p",
        action="store_true",
        help="Preview mode - show proposed changes without executing renames",
    )
    
    parser.add_argument(
        "--recursive",
        "-r",
        action="store_true",
        help="Process subdirectories recursively",
    )
    
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=True,
        help="Show detailed output for each file (default)",
    )
    
    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Suppress per-file output, show only summary",
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "--backup",
        action="store_true",
        help="Make a backup copy of files before renaming (saved in a timestamped folder)",
    )

    parser.add_argument(
        "--backup-dir",
        type=str,
        default=None,
        help="Optional path to place backups (overrides automatic location)",
    )
    
    return parser


def main(args: list[str] | None = None) -> int:
    """Main entry point for CLI.
    
    Args:
        args: Command-line arguments (None = use sys.argv)
        
    Returns:
        Exit code (0 = success, 1 = error, 2 = partial success)
    """
    parser = create_parser()
    parsed_args = parser.parse_args(args)
    
    # Determine output level
    if parsed_args.quiet:
        output_level = OutputLevel.QUIET
    elif parsed_args.verbose:
        output_level = OutputLevel.VERBOSE
    else:
        output_level = OutputLevel.NORMAL
    
    logger = Logger(output_level=output_level)
    
    # Validate folder path
    folder_path = Path(parsed_args.folder_path)
    if not folder_path.exists():
        logger.error(str(folder_path), "Folder not found")
        return 1
    
    if not folder_path.is_dir():
        logger.error(str(folder_path), "Not a directory")
        return 1
    
    # Show header
    if output_level != OutputLevel.QUIET:
        logger.info(f"Processing folder: {folder_path}")
        if parsed_args.preview:
            logger.info("Preview mode - no files will be renamed\n")
        logger.info("Scanning files...")
    
    # Scan folder
    processor = FileProcessor()
    try:
        result = processor.scan_folder(
            folder_path,
            recursive=parsed_args.recursive,
        )
    except Exception as e:
        logger.error(str(folder_path), str(e))
        return 1
    
    # Process files
    renamed_count = 0
    skipped_count = 0
    error_count = len(result.errors)
    
    # Show errors from scanning
    for file_path, error_msg in result.errors:
        logger.error(file_path.name, error_msg)
    
    # Process files that need renaming
    # Prepare backup dir if requested (single location for this run)
    backup_dir_path = None
    if parsed_args.backup:
        if parsed_args.backup_dir:
            backup_dir_path = Path(parsed_args.backup_dir)
        else:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir_path = folder_path / f".datefilerenamer_backup_{ts}"
        try:
            backup_dir_path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.error(str(backup_dir_path), f"Cannot create backup dir: {e}")
            return 1

    for file_item in result.files_to_rename:
        if file_item.proposed_name:
            operation = processor.rename_file(
                file_item,
                dry_run=parsed_args.preview,
                backup=parsed_args.backup,
                backup_dir=backup_dir_path,
            )
            
            if operation.success:
                logger.processing(
                    file_item.original_name,
                    file_item.proposed_name,
                )
                renamed_count += 1
            else:
                logger.error(
                    file_item.original_name,
                    str(operation.error) if operation.error else "Rename failed",
                )
                error_count += 1
    
    # Show skipped files
    for file_item in result.already_formatted:
        logger.skip(file_item.original_name, "already formatted")
        skipped_count += 1
    
    for file_item in result.files_without_dates:
        logger.skip(file_item.original_name, "no date found")
        skipped_count += 1
    
    # Show summary
    logger.summary(
        total=result.total_files,
        renamed=renamed_count,
        skipped=skipped_count,
        errors=error_count,
        duration=result.scan_duration,
    )
    
    # Determine exit code
    if error_count > 0 and renamed_count == 0:
        return 1  # Complete failure
    elif error_count > 0:
        return 2  # Partial success
    else:
        return 0  # Complete success


if __name__ == "__main__":
    sys.exit(main())
