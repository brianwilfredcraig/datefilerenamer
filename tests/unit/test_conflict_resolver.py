"""Unit tests for conflict resolution functionality."""

from pathlib import Path

import pytest

from datefilerenamer.conflict_resolver import ConflictResolver


class TestConflictDetection:
    """Tests for detecting filename conflicts."""

    def test_detect_conflict_when_target_exists(self, temp_dir: Path) -> None:
        """Test that conflict is detected when target file already exists."""
        # Create existing file
        existing = temp_dir / "20241120_report.pdf"
        existing.write_text("existing content")
        
        resolver = ConflictResolver()
        
        # Check if conflict exists
        assert resolver.has_conflict(temp_dir / "20241120_report.pdf") is True

    def test_no_conflict_when_target_does_not_exist(self, temp_dir: Path) -> None:
        """Test that no conflict is detected when target file doesn't exist."""
        resolver = ConflictResolver()
        
        # Check non-existent file
        assert resolver.has_conflict(temp_dir / "20241120_report.pdf") is False


class TestConflictResolution:
    """Tests for resolving filename conflicts."""

    def test_append_suffix_2_for_first_conflict(self, temp_dir: Path) -> None:
        """Test that _2 suffix is appended for first conflict."""
        # Create existing file
        existing = temp_dir / "20241120_report.pdf"
        existing.write_text("existing")
        
        resolver = ConflictResolver()
        resolved = resolver.resolve_conflict(temp_dir / "20241120_report.pdf")
        
        assert resolved.name == "20241120_report_2.pdf"

    def test_append_suffix_3_for_second_conflict(self, temp_dir: Path) -> None:
        """Test that _3 suffix is appended when _2 already exists."""
        # Create existing files
        (temp_dir / "20241120_report.pdf").write_text("existing 1")
        (temp_dir / "20241120_report_2.pdf").write_text("existing 2")
        
        resolver = ConflictResolver()
        resolved = resolver.resolve_conflict(temp_dir / "20241120_report.pdf")
        
        assert resolved.name == "20241120_report_3.pdf"

    def test_increment_suffix_until_unique(self, temp_dir: Path) -> None:
        """Test that suffix increments until a unique name is found."""
        # Create multiple existing files
        (temp_dir / "20241120_report.pdf").write_text("1")
        (temp_dir / "20241120_report_2.pdf").write_text("2")
        (temp_dir / "20241120_report_3.pdf").write_text("3")
        (temp_dir / "20241120_report_4.pdf").write_text("4")
        
        resolver = ConflictResolver()
        resolved = resolver.resolve_conflict(temp_dir / "20241120_report.pdf")
        
        assert resolved.name == "20241120_report_5.pdf"

    def test_preserve_file_extension(self, temp_dir: Path) -> None:
        """Test that file extension is preserved in resolved name."""
        (temp_dir / "20241120_data.csv").write_text("existing")
        
        resolver = ConflictResolver()
        resolved = resolver.resolve_conflict(temp_dir / "20241120_data.csv")
        
        assert resolved.name == "20241120_data_2.csv"
        assert resolved.suffix == ".csv"


class TestMultipleConflicts:
    """Integration tests for multiple simultaneous conflicts."""

    def test_resolve_multiple_conflicts_sequentially(self, temp_dir: Path) -> None:
        """Test that multiple files can be resolved without collision."""
        # Simulate scenario where multiple files would rename to same name
        files_to_rename = [
            "report_2024-11-20.pdf",
            "report-2024-11-20.pdf",
            "report 2024-11-20.pdf",
        ]
        
        # They all would become 20241120_report.pdf
        # First one succeeds, others need conflict resolution
        
        resolver = ConflictResolver()
        resolved_names = []
        
        for filename in files_to_rename:
            target = temp_dir / "20241120_report.pdf"
            
            if target.exists() or str(target) in [str(r) for r in resolved_names]:
                resolved = resolver.resolve_conflict(target)
            else:
                resolved = target
            
            # Simulate creating the file
            resolved.write_text(filename)
            resolved_names.append(resolved)
        
        # Check that all files got unique names
        assert len(resolved_names) == 3
        assert resolved_names[0].name == "20241120_report.pdf"
        assert resolved_names[1].name == "20241120_report_2.pdf"
        assert resolved_names[2].name == "20241120_report_3.pdf"


class TestConflictLimits:
    """Tests for conflict resolution limits."""

    def test_raise_error_after_max_attempts(self, temp_dir: Path) -> None:
        """Test that error is raised if too many conflicts exist."""
        # Create 1000 conflicting files (if we set max to 1000)
        base_path = temp_dir / "20241120_report.pdf"
        
        # For testing, we'll mock a scenario with many conflicts
        # In practice, resolver should have a reasonable limit
        pytest.skip("Max attempt limit to be implemented if needed")
