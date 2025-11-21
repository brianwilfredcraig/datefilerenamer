"""Integration tests for conflict resolution in file processing."""

from pathlib import Path

import pytest

from datefilerenamer.file_processor import FileProcessor
from datefilerenamer.models import FileItem, FileStatus


class TestConflictResolutionIntegration:
    """Test conflict resolution integrated with file processor."""

    def test_rename_with_conflict_resolution(self, temp_dir: Path) -> None:
        """Test that file processor resolves conflicts during rename."""
        # Create original files that will both rename to same target
        file1 = temp_dir / "report_2024-11-20.pdf"
        file1.write_text("first report")
        
        file2 = temp_dir / "report-2024-11-20.pdf"
        file2.write_text("second report")
        
        processor = FileProcessor()
        
        # Process first file
        item1 = FileItem(
            path=file1,
            original_name=file1.name,
            status=FileStatus.NEEDS_RENAME,
            proposed_name="20241120_report.pdf",
        )
        
        op1 = processor.rename_file(item1, dry_run=False)
        assert op1.success is True
        assert (temp_dir / "20241120_report.pdf").exists()
        
        # Process second file - should get conflict resolution
        item2 = FileItem(
            path=file2,
            original_name=file2.name,
            status=FileStatus.NEEDS_RENAME,
            proposed_name="20241120_report.pdf",
        )
        
        op2 = processor.rename_file(item2, dry_run=False)
        assert op2.success is True
        assert (temp_dir / "20241120_report_2.pdf").exists()
        
        # Verify both files exist with different names
        assert (temp_dir / "20241120_report.pdf").read_text() == "first report"
        assert (temp_dir / "20241120_report_2.pdf").read_text() == "second report"

    def test_preview_mode_shows_conflict_resolution(self, temp_dir: Path) -> None:
        """Test that preview mode shows resolved names for conflicts."""
        # Create existing file
        existing = temp_dir / "20241120_data.csv"
        existing.write_text("existing data")
        
        # Create file that will conflict
        new_file = temp_dir / "data_2024-11-20.csv"
        new_file.write_text("new data")
        
        processor = FileProcessor()
        
        # Preview the rename
        item = FileItem(
            path=new_file,
            original_name=new_file.name,
            status=FileStatus.NEEDS_RENAME,
            proposed_name="20241120_data.csv",
        )
        
        op = processor.rename_file(item, dry_run=True)
        assert op.success is True
        assert op.target_path.name == "20241120_data_2.csv"
        
        # Verify original file unchanged
        assert new_file.exists()
        assert not (temp_dir / "20241120_data_2.csv").exists()

    def test_multiple_conflicts_sequential(self, temp_dir: Path) -> None:
        """Test that multiple conflicts are resolved sequentially."""
        # Create base file
        base = temp_dir / "20241120_report.pdf"
        base.write_text("base")
        
        # Create files that will all conflict
        files = []
        for i in range(3):
            f = temp_dir / f"report_{i}_2024-11-20.pdf"
            f.write_text(f"report {i}")
            files.append(f)
        
        processor = FileProcessor()
        
        # Process all files
        for i, file_path in enumerate(files):
            item = FileItem(
                path=file_path,
                original_name=file_path.name,
                status=FileStatus.NEEDS_RENAME,
                proposed_name="20241120_report.pdf",
            )
            
            op = processor.rename_file(item, dry_run=False)
            assert op.success is True
            
            # Each should get incremental suffix
            expected_name = f"20241120_report_{i+2}.pdf"
            assert op.target_path.name == expected_name
            assert (temp_dir / expected_name).exists()

    def test_no_conflict_no_suffix(self, temp_dir: Path) -> None:
        """Test that files without conflicts don't get suffix."""
        file_path = temp_dir / "report_2024-11-20.pdf"
        file_path.write_text("content")
        
        processor = FileProcessor()
        
        item = FileItem(
            path=file_path,
            original_name=file_path.name,
            status=FileStatus.NEEDS_RENAME,
            proposed_name="20241120_report.pdf",
        )
        
        op = processor.rename_file(item, dry_run=False)
        assert op.success is True
        assert op.target_path.name == "20241120_report.pdf"
        assert (temp_dir / "20241120_report.pdf").exists()
