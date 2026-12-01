"""JSON Storage layer for persisting student records."""

import json
import os
from pathlib import Path
import tempfile
from typing import Any, Dict, List


class JSONStorage:
    """Handles loading and saving student records to a JSON file."""

    def __init__(self, filepath: str | Path) -> None:
        """Initialize storage with a file path.

        Args:
            filepath: Path to the JSON data file.
        """
        self.filepath = Path(filepath)

    def load(self) -> List[Dict[str, Any]]:
        """Load records from the JSON file.

        Returns:
            A list of dictionary records. Returns an empty list if the file does not exist.

        Raises:
            ValueError: If the file exists but contains invalid JSON or non-list root structure.
        """
        if not self.filepath.exists():
            return []

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return []
                data = json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to decode JSON from {self.filepath}: {e}") from e

        if not isinstance(data, list):
            raise ValueError(
                f"Expected a list of student records in {self.filepath}, got {type(data).__name__}"
            )

        return data

    def save(self, records: List[Dict[str, Any]]) -> None:
        """Safely save records to the JSON file using an atomic write.

        Args:
            records: List of student record dictionaries to persist.

        Raises:
            OSError: If writing to the file fails.
        """
        # Ensure target directory exists
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

        # Write to a temporary file in the same directory, then atomic rename/replace
        temp_dir = self.filepath.parent
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=temp_dir,
            delete=False,
            suffix=".tmp",
        ) as tmp_file:
            temp_path = Path(tmp_file.name)
            try:
                json.dump(records, tmp_file, indent=4, ensure_ascii=False)
                tmp_file.flush()
                os.fsync(tmp_file.fileno())
            except Exception:
                if temp_path.exists():
                    temp_path.unlink()
                raise

        # Atomic replace
        os.replace(temp_path, self.filepath)
