"""Logging and progress output formatting."""

import sys
from enum import Enum
from typing import TextIO


class OutputLevel(Enum):
    """Output verbosity levels."""

    QUIET = 0
    NORMAL = 1
    VERBOSE = 2


class Logger:
    """Handles formatted output for file processing operations.
    
    Provides consistent message formatting with optional color coding
    for success, skip, and error messages.
    """

    def __init__(
        self,
        output_level: OutputLevel = OutputLevel.VERBOSE,
        stream: TextIO = sys.stdout,
        use_color: bool = True,
    ) -> None:
        """Initialize logger.
        
        Args:
            output_level: Verbosity level for output
            stream: Output stream (default: stdout)
            use_color: Whether to use ANSI color codes
        """
        self.output_level = output_level
        self.stream = stream
        self.use_color = use_color and stream.isatty()

    def _colorize(self, text: str, color_code: str) -> str:
        """Apply ANSI color code to text if colors enabled."""
        if not self.use_color:
            return text
        reset = "\033[0m"
        return f"{color_code}{text}{reset}"

    def processing(self, old_name: str, new_name: str) -> None:
        """Log a file being processed/renamed.
        
        Args:
            old_name: Original filename
            new_name: New filename after renaming
        """
        if self.output_level == OutputLevel.QUIET:
            return
        
        green = "\033[92m"
        message = f"[PROCESSING] {old_name} -> {new_name}"
        self.stream.write(self._colorize(message, green) + "\n")

    def skip(self, filename: str, reason: str) -> None:
        """Log a file being skipped.
        
        Args:
            filename: Name of file being skipped
            reason: Reason for skipping
        """
        if self.output_level == OutputLevel.QUIET:
            return
        
        yellow = "\033[93m"
        message = f"[SKIP] {filename} ({reason})"
        self.stream.write(self._colorize(message, yellow) + "\n")

    def error(self, filename: str, error_msg: str) -> None:
        """Log an error during file processing.
        
        Args:
            filename: Name of file that caused error
            error_msg: Error message
        """
        # Always show errors, even in quiet mode
        red = "\033[91m"
        message = f"[ERROR] {filename} - {error_msg}"
        self.stream.write(self._colorize(message, red) + "\n")

    def info(self, message: str) -> None:
        """Log an informational message.
        
        Args:
            message: Message to log
        """
        if self.output_level == OutputLevel.QUIET:
            return
        
        self.stream.write(message + "\n")

    def summary(
        self,
        total: int,
        renamed: int,
        skipped: int,
        errors: int,
        duration: float,
    ) -> None:
        """Log a summary of operations.
        
        Args:
            total: Total files processed
            renamed: Number of files renamed
            skipped: Number of files skipped
            errors: Number of errors encountered
            duration: Total processing time in seconds
        """
        # Always show summary
        self.stream.write("\nSummary:\n")
        self.stream.write(f"  Total files: {total}\n")
        self.stream.write(f"  Renamed: {renamed}\n")
        self.stream.write(f"  Skipped: {skipped}\n")
        self.stream.write(f"  Errors: {errors}\n")
        self.stream.write(f"\nCompleted in {duration:.1f} seconds\n")
