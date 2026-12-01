"""Test suite package for Student Management System."""

from pathlib import Path
import sys

# Ensure src directory is accessible to test suite
SRC_PATH = Path(__file__).resolve().parent.parent / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))
