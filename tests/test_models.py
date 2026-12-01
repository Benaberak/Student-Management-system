from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from student_management.models import Student


class TestStudentModel(unittest.TestCase):
    """Test suite for Student dataclass validation and serialization."""

    def test_create_valid_student(self) -> None:
        student = Student(
            student_id="S001",
            name="John Doe",
            age=20,
            email="john@example.com",
            course="Physics",
            grade=85.5,
        )
        self.assertEqual(student.student_id, "S001")
        self.assertEqual(student.name, "John Doe")
        self.assertEqual(student.age, 20)
        self.assertEqual(student.email, "john@example.com")
        self.assertEqual(student.course, "Physics")
        self.assertEqual(student.grade, 85.5)

    def test_stripping_whitespace(self) -> None:
        student = Student(
            student_id="  S002  ",
            name="  Jane Doe  ",
            age=22,
            email="  jane@example.com  ",
            course="  Chemistry  ",
            grade=90.0,
        )
        self.assertEqual(student.student_id, "S002")
        self.assertEqual(student.name, "Jane Doe")
        self.assertEqual(student.email, "jane@example.com")
        self.assertEqual(student.course, "Chemistry")

    def test_invalid_student_id_empty(self) -> None:
        with self.assertRaises(ValueError):
            Student("", "John", 20, "john@example.com", "CS", 80.0)
        with self.assertRaises(ValueError):
            Student("   ", "John", 20, "john@example.com", "CS", 80.0)

    def test_invalid_name_empty(self) -> None:
        with self.assertRaises(ValueError):
            Student("S003", "", 20, "john@example.com", "CS", 80.0)
        with self.assertRaises(ValueError):
            Student("S003", "   ", 20, "john@example.com", "CS", 80.0)

    def test_invalid_age(self) -> None:
        # Age <= 0
        with self.assertRaises(ValueError):
            Student("S004", "John", 0, "john@example.com", "CS", 80.0)
        with self.assertRaises(ValueError):
            Student("S004", "John", -5, "john@example.com", "CS", 80.0)
        # Age > 120
        with self.assertRaises(ValueError):
            Student("S004", "John", 125, "john@example.com", "CS", 80.0)
        # Non-numeric age
        with self.assertRaises(ValueError):
            Student("S004", "John", "twenty", "john@example.com", "CS", 80.0)  # type: ignore

    def test_invalid_email(self) -> None:
        invalid_emails = [
            "not-an-email",
            "missing@domain",
            "@missinguser.com",
            "spaces in@mail.com",
            "",
        ]
        for bad_email in invalid_emails:
            with self.subTest(bad_email=bad_email):
                with self.assertRaises(ValueError):
                    Student("S005", "John", 20, bad_email, "CS", 80.0)

    def test_invalid_grade(self) -> None:
        with self.assertRaises(ValueError):
            Student("S006", "John", 20, "john@example.com", "CS", -1.0)
        with self.assertRaises(ValueError):
            Student("S006", "John", 20, "john@example.com", "CS", 100.5)
        with self.assertRaises(ValueError):
            Student("S006", "John", 20, "john@example.com", "CS", "A+")  # type: ignore

    def test_to_dict_and_from_dict(self) -> None:
        original = Student("S007", "Emily", 19, "emily@example.com", "Math", 95.0)
        as_dict = original.to_dict()
        expected = {
            "student_id": "S007",
            "name": "Emily",
            "age": 19,
            "email": "emily@example.com",
            "course": "Math",
            "grade": 95.0,
        }
        self.assertEqual(as_dict, expected)

        reconstructed = Student.from_dict(as_dict)
        self.assertEqual(original, reconstructed)

    def test_from_dict_missing_fields(self) -> None:
        bad_dict = {"student_id": "S008", "name": "Mark"}
        with self.assertRaises(ValueError) as ctx:
            Student.from_dict(bad_dict)
        self.assertIn("Missing required fields", str(ctx.exception))

    def test_update_valid_fields(self) -> None:
        student = Student("S009", "Alex", 20, "alex@example.com", "Arts", 75.0)
        student.update(name="Alexander", age=21, grade=82.0)
        self.assertEqual(student.name, "Alexander")
        self.assertEqual(student.age, 21)
        self.assertEqual(student.grade, 82.0)
        self.assertEqual(student.course, "Arts")

    def test_update_student_id_disallowed(self) -> None:
        student = Student("S010", "Alex", 20, "alex@example.com", "Arts", 75.0)
        with self.assertRaises(ValueError) as ctx:
            student.update(student_id="S999")
        self.assertIn("Student ID cannot be modified", str(ctx.exception))

    def test_update_unknown_field(self) -> None:
        student = Student("S011", "Alex", 20, "alex@example.com", "Arts", 75.0)
        with self.assertRaises(KeyError) as ctx:
            student.update(unknown_field="value")
        self.assertIn("unknown field", str(ctx.exception).lower())

    def test_update_invalid_value_reverts_state(self) -> None:
        student = Student("S012", "Alex", 20, "alex@example.com", "Arts", 75.0)
        with self.assertRaises(ValueError):
            student.update(grade=200.0)
        # Verify grade was not corrupted
        self.assertEqual(student.grade, 75.0)


if __name__ == "__main__":
    unittest.main()
