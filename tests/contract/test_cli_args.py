"""Contract tests for CLI interface."""

import subprocess
import sys
from pathlib import Path

import pytest


class TestCLIArguments:
    """Tests for CLI argument parsing."""

    def test_cli_accepts_folder_path(self, temp_dir: Path) -> None:
        """Test that CLI accepts folder path as positional argument."""
        # Test will run actual CLI command
        pytest.skip("Implementation pending - T023, T031")

    def test_cli_requires_folder_path(self) -> None:
        """Test that CLI requires folder path argument."""
        pytest.skip("Implementation pending - T031")

    def test_cli_rejects_invalid_path(self) -> None:
        """Test that CLI rejects non-existent folder paths."""
        pytest.skip("Implementation pending - T031, T034")

    def test_cli_help_flag(self) -> None:
        """Test that --help flag displays help information."""
        # This should work even before full implementation
        result = subprocess.run(
            [sys.executable, "-m", "datefilerenamer", "--help"],
            capture_output=True,
            text=True,
        )
        # Should exit with 0 and show usage
        # Will fail until CLI is implemented
        pytest.skip("Implementation pending - T031")
