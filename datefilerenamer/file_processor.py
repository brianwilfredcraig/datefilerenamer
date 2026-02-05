"""File scanning and processing operations."""

import time
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from datefilerenamer.conflict_resolver import ConflictResolver
from datefilerenamer.date_parser import extract_date_from_filename, is_already_formatted
from datefilerenamer.models import (
    FileItem,
    FileStatus,
    FolderScanResult,
    PermissionDeniedError,
    RenameOperation,
)


class FileProcessor:
    """Handles file scanning and rename operations."""

    def __init__(self) -> None:
        """Initialize file processor."""
        self._visited_inodes: set[int] = set()
        self._conflict_resolver = ConflictResolver()

    def scan_folder(
        self,
        folder_path: Path,
        recursive: bool = False,
    ) -> FolderScanResult:
        """Scan a folder for files to process.
        
        Args:
            folder_path: Path to folder to scan
            recursive: Whether to scan subdirectories recursively
            
        Returns:
            FolderScanResult containing all discovered files
            
        Raises:
            FileNotFoundError: If folder_path doesn't exist
            PermissionError: If folder cannot be read
        """
        if not folder_path.exists():
            raise FileNotFoundError(f"Folder not found: {folder_path}")
        
        if not folder_path.is_dir():
            raise NotADirectoryError(f"Not a directory: {folder_path}")
        
        start_time = time.time()
        result = FolderScanResult(
            folder_path=folder_path,
            recursive=recursive,
        )
        
        # Reset visited inodes for new scan
        self._visited_inodes.clear()
        
        try:
            if recursive:
                files = folder_path.rglob("*")
            else:
                files = folder_path.iterdir()
            
            for file_path in files:
                # Skip directories
                if not file_path.is_file():
                    continue
                
                # Handle symbolic links - prevent circular loops
                if file_path.is_symlink():
                    try:
                        stat = file_path.stat()
                        inode = stat.st_ino
                        
                        # Skip if we've already visited this inode (circular link)
                        if inode in self._visited_inodes:
                            result.errors.append(
                                (file_path, "Circular symbolic link detected")
                            )
                            continue
                        
                        self._visited_inodes.add(inode)
                    except OSError as e:
                        result.errors.append(
                            (file_path, f"Cannot read symlink: {e}")
                        )
                        continue
                
                # Create FileItem for this file
                file_item = FileItem(
                    path=file_path,
                    original_name=file_path.name,
                    status=FileStatus.PENDING,
                )
                
                # Analyze the file for dates
                file_item = self._analyze_file(file_item)
                
                # Classify into result categories
                if file_item.status == FileStatus.ERROR:
                    result.errors.append((file_path, file_item.error_message or "Unknown error"))
                elif file_item.is_already_formatted:
                    result.already_formatted.append(file_item)
                elif file_item.selected_date is not None:
                    result.files_with_dates.append(file_item)
                else:
                    result.files_without_dates.append(file_item)
                
                result.total_files += 1
                
        except PermissionError as e:
            raise PermissionDeniedError(f"Cannot read folder: {e}") from e
        
        result.scan_duration = time.time() - start_time
        return result

    def _analyze_file(self, file_item: FileItem) -> FileItem:
        """Analyze a file to detect dates and determine processing status.
        
        Args:
            file_item: FileItem to analyze
            
        Returns:
            Updated FileItem with analysis results
        """
        file_item.status = FileStatus.ANALYZING
        
        # Check if already formatted
        if is_already_formatted(file_item.original_name):
            file_item.status = FileStatus.SKIP_ALREADY_FORMATTED
            return file_item
        
        # Extract date from filename
        try:
            date = extract_date_from_filename(file_item.original_name)
            if date:
                file_item.detected_dates = [date]
                file_item.selected_date = date
                file_item.proposed_name = self.generate_proposed_name(
                    file_item.original_name, date
                )
                file_item.status = FileStatus.NEEDS_RENAME
            else:
                file_item.status = FileStatus.SKIP_NO_DATE
        except Exception as e:
            file_item.status = FileStatus.ERROR
            file_item.error_message = str(e)
        
        return file_item

    def generate_proposed_name(self, original_name: str, date: datetime) -> str:
        """Generate proposed filename in YYYYMMDD_filename format.
        
        Args:
            original_name: Original filename
            date: Date to use for prefix
            
        Returns:
            Proposed new filename
            
        Raises:
            ValueError: If proposed name would exceed 255 character limit
        """
        # Format date as YYYYMMDD
        date_prefix = date.strftime("%Y%m%d")
        
        # Get file extension
        path = Path(original_name)
        stem = path.stem
        suffix = path.suffix
        
        # Remove any existing date patterns from stem to avoid duplication
        # Simple approach: just use the stem as-is for MVP
        clean_stem = stem
        
        # Construct new filename
        proposed = f"{date_prefix}_{clean_stem}{suffix}"
        
        # Validate length
        if len(proposed) > 255:
            raise ValueError(f"Proposed filename too long: {len(proposed)} characters")
        
        return proposed

    def rename_file(
        self,
        file_item: FileItem,
        dry_run: bool = False,
        backup: bool = False,
        backup_dir: Optional[Path] = None,
    ) -> RenameOperation:
        """Rename a file based on its FileItem.
        
        Args:
            file_item: FileItem with proposed name
            dry_run: If True, don't actually rename (preview mode)
            
        Returns:
            RenameOperation with result
        """
        if not file_item.proposed_name:
            raise ValueError("FileItem has no proposed name")
        
        source_path = file_item.path
        target_path = source_path.parent / file_item.proposed_name
        
        # Check for conflicts and resolve if necessary
        if self._conflict_resolver.has_conflict(target_path):
            target_path = self._conflict_resolver.resolve_conflict(target_path)
            # Update the file item with the resolved name
            file_item.proposed_name = target_path.name
        
        operation = RenameOperation(
            file_item=file_item,
            source_path=source_path,
            target_path=target_path,
            timestamp=datetime.now(),
            dry_run=dry_run,
        )
        
        if dry_run:
            # Preview mode - don't actually rename
            operation.success = True
            return operation
        
        # Perform actual rename
        try:
            # Backup original file if requested
            if backup and backup_dir is not None:
                try:
                    backup_dir.mkdir(parents=True, exist_ok=True)
                    backup_target = backup_dir / source_path.name
                    shutil.copy2(source_path, backup_target)
                except Exception as e:
                    # If backup fails, record error but proceed with rename attempt
                    operation.error = e
                    operation.success = False
                    file_item.status = FileStatus.ERROR
                    file_item.error_message = f"Backup failed: {e}"
                    return operation

            source_path.rename(target_path)
            operation.success = True
            file_item.status = FileStatus.RENAMED
        except PermissionError as e:
            operation.error = PermissionDeniedError(f"Permission denied: {e}")
            operation.success = False
            file_item.status = FileStatus.ERROR
            file_item.error_message = str(e)
        except OSError as e:
            operation.error = e
            operation.success = False
            file_item.status = FileStatus.ERROR
            file_item.error_message = str(e)
        
        return operation
