from pathlib import Path
import sys
import tempfile
import unittest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from student_management.models import Student
from student_management.storage import JSONStorage
from student_management.manager import StudentManager
from student_management.api import create_api_app


class TestStudentAPI(unittest.TestCase):
    """Test suite for FastAPI REST API endpoints."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_file = Path(self.temp_dir.name) / "test_students.json"
        self.storage = JSONStorage(self.storage_file)
        self.manager = StudentManager(storage=self.storage)

        # Populate initial test data
        self.manager.add_student(Student("S101", "Alice Johnson", 20, "alice@example.com", "Computer Science", 92.5))
        self.manager.add_student(Student("S102", "Bob Smith", 22, "bob@example.com", "Mechanical Engineering", 84.0))
        self.manager.add_student(Student("S103", "Carol Williams", 21, "carol@example.com", "Data Science", 88.0))
        self.manager.save()

        app = create_api_app(self.manager)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_get_students_all(self) -> None:
        res = self.client.get("/api/students")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data), 3)

    def test_get_students_search_filter(self) -> None:
        res = self.client.get("/api/students?q=Alice")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["student_id"], "S101")

    def test_get_students_course_filter(self) -> None:
        res = self.client.get("/api/students?course=Data%20Science")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["student_id"], "S103")

    def test_get_students_sort_grade_desc(self) -> None:
        res = self.client.get("/api/students?sort_by=grade&order=desc")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual([d["student_id"] for d in data], ["S101", "S103", "S102"])

    def test_get_student_by_id_found(self) -> None:
        res = self.client.get("/api/students/S101")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["name"], "Alice Johnson")

    def test_get_student_by_id_not_found(self) -> None:
        res = self.client.get("/api/students/S999")
        self.assertEqual(res.status_code, 404)

    def test_create_student_success(self) -> None:
        payload = {
            "student_id": "S104",
            "name": "David Brown",
            "age": 23,
            "email": "david@example.com",
            "course": "Cybersecurity",
            "grade": 91.0,
        }
        res = self.client.post("/api/students", json=payload)
        self.assertEqual(res.status_code, 201)
        created = res.json()
        self.assertEqual(created["student_id"], "S104")

        # Verify persisted to storage
        new_mgr = StudentManager(storage=self.storage)
        new_mgr.load()
        self.assertEqual(new_mgr.count(), 4)

    def test_create_student_duplicate_id_conflict(self) -> None:
        payload = {
            "student_id": "S101",
            "name": "Duplicate Alice",
            "age": 21,
            "email": "dup@example.com",
            "course": "Art",
            "grade": 75.0,
        }
        res = self.client.post("/api/students", json=payload)
        self.assertEqual(res.status_code, 409)

    def test_create_student_invalid_data(self) -> None:
        payload = {
            "student_id": "S105",
            "name": "Bad Age",
            "age": 150,  # Invalid age > 120
            "email": "badage@example.com",
            "course": "Art",
            "grade": 80.0,
        }
        res = self.client.post("/api/students", json=payload)
        self.assertEqual(res.status_code, 422)

    def test_update_student_success(self) -> None:
        update_payload = {"name": "Alice J. Updated", "grade": 97.5}
        res = self.client.put("/api/students/S101", json=update_payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["name"], "Alice J. Updated")
        self.assertEqual(data["grade"], 97.5)

    def test_update_student_not_found(self) -> None:
        res = self.client.put("/api/students/S999", json={"name": "Ghost"})
        self.assertEqual(res.status_code, 404)

    def test_delete_student_success(self) -> None:
        res = self.client.delete("/api/students/S101")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self.manager.count(), 2)

        # Verify not found afterwards
        res2 = self.client.get("/api/students/S101")
        self.assertEqual(res2.status_code, 404)

    def test_delete_student_not_found(self) -> None:
        res = self.client.delete("/api/students/S999")
        self.assertEqual(res.status_code, 404)

    def test_get_stats(self) -> None:
        res = self.client.get("/api/stats")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["total"], 3)
        self.assertEqual(data["top_student"]["name"], "Alice Johnson")
        self.assertAlmostEqual(data["average_grade"], (92.5 + 84.0 + 88.0) / 3, places=2)
        self.assertEqual(data["courses_count"], 3)


if __name__ == "__main__":
    unittest.main()
