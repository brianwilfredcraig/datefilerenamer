"""Unit tests for file processing functionality."""

from pathlib import Path

import pytest

from datefilerenamer.file_processor import FileProcessor


class TestProposedNameGeneration:
    """Tests for generating proposed filenames."""

    def test_generate_yyyymmdd_format(self) -> None:
        """Test that proposed name uses YYYYMMDD_filename format."""
        # This will be implemented in FileProcessor
        processor = FileProcessor()
        # Placeholder - actual method doesn't exist yet
        # proposed = processor.generate_proposed_name("report_2024-11-20.pdf", datetime(2024, 11, 20))
        # assert proposed == "20241120_report.pdf"
        pytest.skip("Implementation pending - T027")

    def test_preserve_file_extension(self) -> None:
        """Test that file extensions are preserved."""
        pytest.skip("Implementation pending - T027")


class TestFileExtensions:
    """Tests for preserving various file extensions."""

    @pytest.mark.parametrize(
        "filename,expected_ext",
        [
            ("document_2024-01-15.pdf", ".pdf"),
            ("data_2024-01-15.csv", ".csv"),
            ("notes_2024-01-15.txt", ".txt"),
            ("report_2024-01-15.docx", ".docx"),
        ],
    )
    def test_various_extensions_preserved(
        self, filename: str, expected_ext: str
    ) -> None:
        """Test that various file extensions are preserved correctly."""
        pytest.skip("Implementation pending - T027")


class TestSymlinkHandling:
    """Tests for symbolic link handling."""

    def test_detect_circular_symlink(self, temp_dir: Path) -> None:
        """Test that circular symbolic links are detected and prevented."""
        # Create a circular symlink scenario
        file_a = temp_dir / "file_a.txt"
        file_a.write_text("content")
        
        link_b = temp_dir / "link_b.txt"
        link_c = temp_dir / "link_c.txt"
        
        # Try to create circular links (may not work on all platforms)
        try:
            link_b.symlink_to(link_c)
            link_c.symlink_to(link_b)
        except OSError:
            pytest.skip("Platform doesn't support symlinks")
        
        # Scanning should detect and skip circular links
        processor = FileProcessor()
        result = processor.scan_folder(temp_dir, recursive=False)
        
        # Should have errors for circular links
        assert len(result.errors) > 0
        error_messages = [msg for _, msg in result.errors]
        assert any("Circular" in msg for msg in error_messages)

    def test_follow_valid_symlinks(self, temp_dir: Path) -> None:
        """Test that valid symbolic links to files are followed."""
        # Create a real file
        real_file = temp_dir / "real_file_2024-01-15.txt"
        real_file.write_text("content")
        
        # Create a symlink to it
        link_file = temp_dir / "link_2024-01-15.txt"
        try:
            link_file.symlink_to(real_file)
        except OSError:
            pytest.skip("Platform doesn't support symlinks")
        
        processor = FileProcessor()
        result = processor.scan_folder(temp_dir, recursive=False)
        
        # Both files should be found
        assert result.total_files >= 2
