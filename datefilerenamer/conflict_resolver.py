"""Conflict resolution for duplicate filename targets."""

from pathlib import Path


class ConflictResolver:
    """Handles filename conflicts by appending incremental suffixes."""

    def __init__(self, max_attempts: int = 1000) -> None:
        """Initialize conflict resolver.

        Args:
            max_attempts: Maximum number of suffix attempts before giving up.
        """
        self.max_attempts = max_attempts

    def has_conflict(self, target_path: Path) -> bool:
        """Check if target filename already exists.

        Args:
            target_path: The proposed target file path.

        Returns:
            True if a file with that name already exists, False otherwise.
        """
        return target_path.exists()

    def resolve_conflict(self, target_path: Path) -> Path:
        """Resolve filename conflict by appending incremental suffix.

        Args:
            target_path: The proposed target file path that conflicts.

        Returns:
            A unique file path with suffix appended (e.g., _2, _3, etc.).

        Raises:
            RuntimeError: If unable to find unique name after max_attempts.
        """
        if not self.has_conflict(target_path):
            return target_path

        # Extract components
        parent = target_path.parent
        stem = target_path.stem
        suffix = target_path.suffix

        # Try incrementing suffixes until we find a unique name
        for attempt in range(2, self.max_attempts + 2):
            candidate = parent / f"{stem}_{attempt}{suffix}"
            if not candidate.exists():
                return candidate

        # If we get here, we've exhausted all attempts
        raise RuntimeError(
            f"Unable to resolve conflict for {target_path} "
            f"after {self.max_attempts} attempts"
        )
