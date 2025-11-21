"""Pytest configuration and shared fixtures."""

import tempfile
from pathlib import Path
from typing import Iterator

import pytest


@pytest.fixture
def temp_dir() -> Iterator[Path]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_files(temp_dir: Path) -> list[Path]:
    """Create sample test files with various date formats."""
    files = [
        "report_2024-01-15.pdf",
        "data_12-31-2024.csv",
        "notes_Jan_5_2024.txt",
        "meeting-notes-2024-11-20.docx",
        "nodates.txt",
        "20241120_already_formatted.pdf",
    ]
    
    created_files = []
    for filename in files:
        file_path = temp_dir / filename
        file_path.write_text(f"Test content for {filename}")
        created_files.append(file_path)
    
    return created_files
