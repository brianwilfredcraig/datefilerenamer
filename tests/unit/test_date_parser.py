"""Unit tests for date parsing functionality."""

from datetime import datetime

import pytest

# Import will fail until we implement date_parser module
from datefilerenamer.date_parser import (
    find_all_dates,
    get_earliest_date,
    is_already_formatted,
)


class TestAlreadyFormatted:
    """Tests for detecting already-formatted filenames."""

    def test_detects_yyyymmdd_prefix(self) -> None:
        """Test that YYYYMMDD_ prefix is detected."""
        assert is_already_formatted("20241120_report.pdf") is True

    def test_rejects_non_formatted(self) -> None:
        """Test that non-formatted filenames are not detected."""
        assert is_already_formatted("report_2024-11-20.pdf") is False

    def test_rejects_date_without_underscore(self) -> None:
        """Test that date without underscore separator is not detected."""
        assert is_already_formatted("20241120report.pdf") is False


class TestDateExtraction:
    """Tests for extracting dates from filenames."""

    def test_extract_iso_format(self) -> None:
        """Test extraction of ISO 8601 date format."""
        dates = find_all_dates("report_2024-11-20.pdf")
        assert len(dates) == 1
        assert dates[0] == datetime(2024, 11, 20)

    def test_extract_us_format(self) -> None:
        """Test extraction of US date format."""
        dates = find_all_dates("data_12-31-2024.csv")
        assert len(dates) == 1
        assert dates[0] == datetime(2024, 12, 31)

    def test_extract_month_name_short(self) -> None:
        """Test extraction of date with abbreviated month name."""
        dates = find_all_dates("notes_Jan_5_2024.txt")
        assert len(dates) == 1
        assert dates[0] == datetime(2024, 1, 5)

    def test_extract_month_name_full(self) -> None:
        """Test extraction of date with full month name."""
        dates = find_all_dates("notes_January_5_2024.txt")
        assert len(dates) == 1
        assert dates[0] == datetime(2024, 1, 5)

    def test_no_dates_found(self) -> None:
        """Test that files without dates return empty list."""
        dates = find_all_dates("nodates.txt")
        assert len(dates) == 0

    def test_invalid_date_ignored(self) -> None:
        """Test that invalid dates are ignored."""
        dates = find_all_dates("file_2024-13-45.txt")
        assert len(dates) == 0


class TestMultipleDates:
    """Tests for handling multiple dates in filename."""

    def test_multiple_dates_returns_all(self) -> None:
        """Test that all dates are found when multiple exist."""
        dates = find_all_dates("report_2024-01-15_edited_2024-03-20.pdf")
        assert len(dates) == 2

    def test_dates_sorted_chronologically(self) -> None:
        """Test that dates are returned in chronological order."""
        dates = find_all_dates("report_2024-03-20_edited_2024-01-15.pdf")
        assert dates[0] < dates[1]
        assert dates[0] == datetime(2024, 1, 15)
        assert dates[1] == datetime(2024, 3, 20)


class TestEarliestDate:
    """Tests for selecting earliest date."""

    def test_get_earliest_from_multiple(self) -> None:
        """Test that earliest date is selected from multiple."""
        earliest = get_earliest_date("report_2024-01-15_edited_2024-03-20.pdf")
        assert earliest == datetime(2024, 1, 15)

    def test_get_earliest_from_single(self) -> None:
        """Test that single date is returned."""
        earliest = get_earliest_date("report_2024-11-20.pdf")
        assert earliest == datetime(2024, 11, 20)

    def test_returns_none_when_no_dates(self) -> None:
        """Test that None is returned when no dates found."""
        earliest = get_earliest_date("nodates.txt")
        assert earliest is None


class TestAmbiguousDates:
    """Tests for ISO 8601 preference with ambiguous dates."""

    def test_ambiguous_date_iso_preference(self) -> None:
        """Test that ambiguous dates use ISO 8601 ordering (MM-DD not DD-MM)."""
        # With dayfirst=False (ISO preference), 05-03-2024 should be May 3, not March 5
        dates = find_all_dates("file_05-03-2024.txt")
        assert len(dates) == 1
        # Should be interpreted as month=5, day=3 (ISO ordering)
        assert dates[0].month == 5
        assert dates[0].day == 3
