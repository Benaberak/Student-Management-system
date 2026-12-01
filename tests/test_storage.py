from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from student_management.storage import JSONStorage


class TestJSONStorage(unittest.TestCase):
    """Test suite for reading, writing, and error handling in JSONStorage."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_load_non_existent_file_returns_empty_list(self) -> None:
        storage = JSONStorage(self.base_path / "does_not_exist.json")
        self.assertEqual(storage.load(), [])

    def test_load_empty_file_returns_empty_list(self) -> None:
        file_path = self.base_path / "empty.json"
        file_path.write_text("   ", encoding="utf-8")
        storage = JSONStorage(file_path)
        self.assertEqual(storage.load(), [])

    def test_save_and_load_round_trip(self) -> None:
        file_path = self.base_path / "subfolder" / "students.json"
        storage = JSONStorage(file_path)

        sample_data = [
            {
                "student_id": "S101",
                "name": "Alice Johnson",
                "age": 20,
                "email": "alice@example.com",
                "course": "CS",
                "grade": 95.0,
            }
        ]

        storage.save(sample_data)
        self.assertTrue(file_path.exists())

        loaded_data = storage.load()
        self.assertEqual(loaded_data, sample_data)

    def test_load_corrupt_json_raises_value_error(self) -> None:
        file_path = self.base_path / "corrupt.json"
        file_path.write_text("NOT VALID JSON {{{", encoding="utf-8")
        storage = JSONStorage(file_path)

        with self.assertRaises(ValueError) as ctx:
            storage.load()
        self.assertIn("Failed to decode JSON", str(ctx.exception))

    def test_load_non_list_json_raises_value_error(self) -> None:
        file_path = self.base_path / "dict_root.json"
        file_path.write_text('{"key": "value"}', encoding="utf-8")
        storage = JSONStorage(file_path)

        with self.assertRaises(ValueError) as ctx:
            storage.load()
        self.assertIn("Expected a list", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
