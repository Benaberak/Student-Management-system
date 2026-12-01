
"""Application entry point for the Student Management System."""

import argparse
from pathlib import Path
import sys

# Ensure src directory is in Python path
PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from student_management.storage import JSONStorage
from student_management.manager import StudentManager
from student_management.cli import StudentCLI


def main() -> None:
    """Parse arguments, initialize system components, and run the CLI."""
    parser = argparse.ArgumentParser(
        description="Student Management System - Manage student records with JSON persistence."
    )
    parser.add_argument(
        "--data-file",
        type=str,
        default=str(PROJECT_ROOT / "data" / "students.json"),
        help="Path to JSON file used for student records persistence (default: data/students.json)",
    )
    args = parser.parse_args()

    storage_path = Path(args.data_file)
    storage = JSONStorage(storage_path)
    manager = StudentManager(storage=storage)

    # Automatically load existing records if file is present
    if storage_path.exists():
        try:
            manager.load()
            print(f"[i] Loaded {manager.count()} existing record(s) from {storage_path.name}.")
        except Exception as e:
            print(f"[!] Warning: Could not load existing records: {e}")

    cli = StudentCLI(manager)
    cli.run()


if __name__ == "__main__":
    main()
