"""Date parsing and detection in filenames."""

import re
from datetime import datetime

from dateutil import parser as dateutil_parser

from datefilerenamer.models import InvalidDateFormat


def is_already_formatted(filename: str) -> bool:
    """Check if filename already has YYYYMMDD_ prefix format.
    
    Args:
        filename: Filename to check
        
    Returns:
        True if filename starts with YYYYMMDD_ pattern, False otherwise
    """
    return bool(re.match(r'^\d{8}_', filename))


def find_all_dates(filename: str) -> list[datetime]:
    """Find all dates in a filename and return them chronologically sorted.
    
    Uses dateutil.parser with ISO 8601 preference (dayfirst=False) for
    ambiguous formats.
    
    Args:
        filename: Filename to search for dates
        
    Returns:
        List of datetime objects found, sorted chronologically (earliest first)
    """
    dates: list[datetime] = []
    
    # Define regex patterns for common date formats
    patterns = [
        r'\d{4}-\d{2}-\d{2}',  # ISO format: YYYY-MM-DD
        r'\d{2}-\d{2}-\d{4}',  # Dashed: MM-DD-YYYY or DD-MM-YYYY
        r'\d{8}',              # Compact: YYYYMMDD
        # Month name patterns: allow spaces, underscores or hyphens between parts
        # Examples: "January 5 2024", "Jan_5_2024", "Jan-5,2024"
        r'[A-Za-z]{3,}(?:[ _-]+)\d{1,2},?(?:[ _-]+)\d{4}',
    ]
    
    # Find all potential date strings
    for pattern in patterns:
        for match in re.finditer(pattern, filename):
            date_str = match.group()
            # Normalize separators (underscores or hyphens) to spaces so
            # dateutil can parse month-name formats like "Jan_5_2024".
            date_str = re.sub(r'[_-]+', ' ', date_str).strip()
            try:
                # Parse with ISO 8601 preference (dayfirst=False)
                # fuzzy=False to avoid extracting non-dates
                parsed_date = dateutil_parser.parse(
                    date_str,
                    dayfirst=False,
                    fuzzy=False
                )
                dates.append(parsed_date)
            except (ValueError, dateutil_parser.ParserError):
                # Invalid date or unparseable, skip
                continue
    
    # Return chronologically sorted (earliest first)
    return sorted(dates)


def get_earliest_date(filename: str) -> datetime | None:
    """Get the earliest date found in a filename.
    
    Args:
        filename: Filename to search for dates
        
    Returns:
        Earliest datetime found, or None if no dates found
    """
    dates = find_all_dates(filename)
    return dates[0] if dates else None


def extract_date_from_filename(filename: str) -> datetime | None:
    """Extract the preferred date from a filename.
    
    This is the main function for date extraction, using earliest date strategy.
    
    Args:
        filename: Filename to extract date from
        
    Returns:
        Extracted datetime, or None if no valid date found
    """
    return get_earliest_date(filename)
