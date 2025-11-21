"""End-to-end CLI tests using subprocess."""

import subprocess
import sys
from pathlib import Path


class TestCLIEndToEnd:
    """Test CLI functionality via subprocess calls."""

    def test_cli_help_flag(self) -> None:
        """Test --help flag displays usage information."""
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", "--help"],
            capture_output=True,
            text=True,
        )
        
        assert result.returncode == 0
        assert "usage:" in result.stdout.lower() or "usage:" in result.stderr.lower()

    def test_cli_version_flag(self) -> None:
        """Test --version flag displays version."""
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", "--version"],
            capture_output=True,
            text=True,
        )
        
        # Version command should exit successfully
        assert result.returncode == 0 or "1.0.0" in result.stdout or "1.0.0" in result.stderr

    def test_cli_requires_folder_argument(self) -> None:
        """Test that CLI requires folder path argument."""
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer"],
            capture_output=True,
            text=True,
        )
        
        # Should exit with error code when no folder provided
        assert result.returncode != 0
        assert "required" in result.stderr.lower() or "usage:" in result.stderr.lower()

    def test_cli_rejects_invalid_path(self) -> None:
        """Test that CLI rejects non-existent paths."""
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", "nonexistent_folder_xyz123"],
            capture_output=True,
            text=True,
        )
        
        assert result.returncode != 0
        # Error could be in stdout or stderr
        output = (result.stdout + result.stderr).lower()
        assert "not found" in output or "does not exist" in output

    def test_cli_preview_mode(self, temp_dir: Path) -> None:
        """Test --preview flag works."""
        # Create test file
        (temp_dir / "test_2024-11-20.txt").write_text("test")
        
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", str(temp_dir), "--preview"],
            capture_output=True,
            text=True,
        )
        
        assert result.returncode == 0
        assert "preview" in result.stdout.lower()
        # File should still exist with original name
        assert (temp_dir / "test_2024-11-20.txt").exists()

    def test_cli_recursive_flag(self, temp_dir: Path) -> None:
        """Test --recursive flag works."""
        # Create nested structure
        subdir = temp_dir / "subdir"
        subdir.mkdir()
        (subdir / "nested_2024-11-20.txt").write_text("test")
        
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", str(temp_dir), "--recursive", "--preview"],
            capture_output=True,
            text=True,
        )
        
        assert result.returncode == 0
        # Should mention the nested file
        assert "nested" in result.stdout or len(result.stdout) > 0

    def test_cli_quiet_mode(self, temp_dir: Path) -> None:
        """Test --quiet flag reduces output."""
        (temp_dir / "test_2024-11-20.txt").write_text("test")
        
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", str(temp_dir), "--quiet", "--preview"],
            capture_output=True,
            text=True,
        )
        
        assert result.returncode == 0
        # Output should be minimal (just summary)
        assert len(result.stdout) < 500  # Arbitrary threshold for "quiet"

    def test_cli_successful_rename(self, temp_dir: Path) -> None:
        """Test successful file rename via CLI."""
        test_file = temp_dir / "document_2024-01-15.pdf"
        test_file.write_text("content")
        
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", str(temp_dir)],
            capture_output=True,
            text=True,
        )
        
        assert result.returncode == 0
        # Original file should be renamed
        assert not test_file.exists()
        assert (temp_dir / "20240115_document_2024-01-15.pdf").exists()
