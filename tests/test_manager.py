from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from student_management.models import Student
from student_management.storage import JSONStorage
from student_management.manager import StudentManager


class TestStudentManager(unittest.TestCase):
    """Test suite for StudentManager operations."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_file = Path(self.temp_dir.name) / "test_students.json"
        self.storage = JSONStorage(self.storage_file)
        self.manager = StudentManager(storage=self.storage)

        self.sample_s1 = Student("S001", "Alice", 20, "alice@example.com", "CS", 90.0)
        self.sample_s2 = Student("S002", "Bob", 22, "bob@example.com", "Math", 85.0)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_student(self) -> None:
        added = self.manager.add_student(self.sample_s1)
        self.assertEqual(added.student_id, "S001")
        self.assertEqual(self.manager.count(), 1)
        self.assertEqual(self.manager.get_student("S001"), self.sample_s1)

    def test_add_duplicate_student_id_raises_value_error(self) -> None:
        self.manager.add_student(self.sample_s1)
        duplicate = Student("S001", "Another Alice", 21, "another@example.com", "Bio", 88.0)
        with self.assertRaises(ValueError) as ctx:
            self.manager.add_student(duplicate)
        self.assertIn("already exists", str(ctx.exception))

    def test_add_duplicate_student_id_case_insensitive(self) -> None:
        self.manager.add_student(self.sample_s1)
        duplicate = Student("s001", "Another Alice", 21, "another@example.com", "Bio", 88.0)
        with self.assertRaises(ValueError) as ctx:
            self.manager.add_student(duplicate)
        self.assertIn("already exists", str(ctx.exception))

    def test_get_student_case_insensitive(self) -> None:
        self.manager.add_student(self.sample_s1)
        found = self.manager.get_student("s001")
        self.assertIsNotNone(found)
        self.assertEqual(found.student_id, "S001")

    def test_delete_student_case_insensitive(self) -> None:
        self.manager.add_student(self.sample_s1)
        self.assertTrue(self.manager.delete_student("s001"))
        self.assertEqual(self.manager.count(), 0)

    def test_get_student_not_found(self) -> None:
        self.assertIsNone(self.manager.get_student("NON_EXISTENT"))

    def test_search_by_id(self) -> None:
        self.manager.add_student(self.sample_s1)
        found = self.manager.search_by_id("S001")
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "Alice")

        not_found = self.manager.search_by_id("UNKNOWN")
        self.assertIsNone(not_found)

    def test_get_all_students_sorting(self) -> None:
        s_z = Student("S010", "Zara", 23, "zara@example.com", "EE", 89.0)
        s_a = Student("S005", "Aaron", 19, "aaron@example.com", "CS", 92.0)
        self.manager.add_student(s_z)
        self.manager.add_student(s_a)

        # Sort by ID
        by_id = self.manager.get_all_students(sort_by="id")
        self.assertEqual([s.student_id for s in by_id], ["S005", "S010"])

        # Sort by Name
        by_name = self.manager.get_all_students(sort_by="name")
        self.assertEqual([s.name for s in by_name], ["Aaron", "Zara"])

    def test_update_student_success(self) -> None:
        self.manager.add_student(self.sample_s1)
        updated = self.manager.update_student("S001", name="Alice Updated", grade=98.5)
        self.assertEqual(updated.name, "Alice Updated")
        self.assertEqual(updated.grade, 98.5)
        self.assertEqual(self.manager.get_student("S001").name, "Alice Updated")

    def test_update_student_not_found(self) -> None:
        with self.assertRaises(KeyError) as ctx:
            self.manager.update_student("S999", name="Nobody")
        self.assertIn("not found", str(ctx.exception))

    def test_update_student_invalid_data(self) -> None:
        self.manager.add_student(self.sample_s1)
        with self.assertRaises(ValueError):
            self.manager.update_student("S001", grade=150.0)
        # Grade should remain unchanged
        self.assertEqual(self.manager.get_student("S001").grade, 90.0)

    def test_delete_student_success(self) -> None:
        self.manager.add_student(self.sample_s1)
        self.assertEqual(self.manager.count(), 1)
        result = self.manager.delete_student("S001")
        self.assertTrue(result)
        self.assertEqual(self.manager.count(), 0)
        self.assertIsNone(self.manager.get_student("S001"))

    def test_delete_student_not_found(self) -> None:
        with self.assertRaises(KeyError) as ctx:
            self.manager.delete_student("S999")
        self.assertIn("not found", str(ctx.exception))

    def test_save_and_load_persistence(self) -> None:
        self.manager.add_student(self.sample_s1)
        self.manager.add_student(self.sample_s2)
        self.manager.save()

        # Create a fresh manager pointing to the same storage
        new_manager = StudentManager(storage=self.storage)
        self.assertEqual(new_manager.count(), 0)
        new_manager.load()
        self.assertEqual(new_manager.count(), 2)

        s1 = new_manager.get_student("S001")
        self.assertIsNotNone(s1)
        self.assertEqual(s1.name, "Alice")
        self.assertEqual(s1.grade, 90.0)

    def test_storage_not_configured_raises_runtime_error(self) -> None:
        manager_no_storage = StudentManager(storage=None)
        with self.assertRaises(RuntimeError):
            manager_no_storage.save()
        with self.assertRaises(RuntimeError):
            manager_no_storage.load()


if __name__ == "__main__":
    unittest.main()
