"""Integration tests for end-to-end folder processing."""

from pathlib import Path

import pytest


class TestBasicRename:
    """Integration tests for basic file renaming functionality."""

    def test_end_to_end_folder_processing(self, temp_dir: Path) -> None:
        """Test complete folder processing workflow."""
        from datefilerenamer.file_processor import FileProcessor
        
        # Create test files with dates
        (temp_dir / "report_2024-01-15.pdf").write_text("report 1")
        (temp_dir / "data-2024-02-20.csv").write_text("data")
        (temp_dir / "notes_2024-03-10.txt").write_text("notes")
        
        processor = FileProcessor()
        
        # Scan folder
        result = processor.scan_folder(temp_dir, recursive=False)
        assert result.total_files == 3
        assert len(result.files_to_rename) == 3
        
        # Rename all files
        for item in result.files_to_rename:
            op = processor.rename_file(item, dry_run=False)
            assert op.success is True
        
        # Verify files renamed
        assert (temp_dir / "20240115_report_2024-01-15.pdf").exists()
        assert (temp_dir / "20240220_data-2024-02-20.csv").exists()
        assert (temp_dir / "20240310_notes_2024-03-10.txt").exists()

    def test_skips_files_without_dates(self, temp_dir: Path) -> None:
        """Test that files without dates are left unchanged."""
        from datefilerenamer.file_processor import FileProcessor
        
        # Create files without dates
        (temp_dir / "readme.txt").write_text("readme")
        (temp_dir / "config.ini").write_text("config")
        (temp_dir / "photo.jpg").write_text("photo")
        
        processor = FileProcessor()
        result = processor.scan_folder(temp_dir, recursive=False)
        
        assert result.total_files == 3
        assert len(result.files_without_dates) == 3
        assert len(result.files_to_rename) == 0

    def test_skips_already_formatted_files(self, temp_dir: Path) -> None:
        """Test that files already in YYYYMMDD_ format are skipped."""
        from datefilerenamer.file_processor import FileProcessor
        
        # Create already formatted files
        (temp_dir / "20240115_report.pdf").write_text("report")
        (temp_dir / "20240220_data.csv").write_text("data")
        
        processor = FileProcessor()
        result = processor.scan_folder(temp_dir, recursive=False)
        
        assert result.total_files == 2
        assert len(result.already_formatted) == 2
        assert len(result.files_to_rename) == 0
