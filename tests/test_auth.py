from pathlib import Path
import sys
import tempfile
import unittest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from student_management.models import Student
from student_management.storage import JSONStorage
from student_management.manager import StudentManager
from student_management.auth import AuthManager, hash_password, verify_password
from student_management.api import create_api_app


class TestAuth(unittest.TestCase):
    """Test suite for authentication engine and access restrictions."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)
        
        self.students_file = self.base_path / "students.json"
        self.users_file = self.base_path / "users.json"

        self.student_storage = JSONStorage(self.students_file)
        self.user_storage = JSONStorage(self.users_file)

        self.student_manager = StudentManager(storage=self.student_storage)
        self.student_manager.add_student(Student("S101", "Alice", 20, "alice@example.com", "CS", 90.0))
        self.student_manager.save()

        self.auth_manager = AuthManager(storage=self.user_storage)

        app = create_api_app(self.student_manager, auth_manager=self.auth_manager)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_default_admin_created(self) -> None:
        admin = self.auth_manager.authenticate("admin", "admin123")
        self.assertIsNotNone(admin)
        self.assertEqual(admin.role, "admin")

    def test_register_and_authenticate_user(self) -> None:
        user = self.auth_manager.register("teacher_bob", "bob@school.edu", "securePass123", role="staff")
        self.assertEqual(user.username, "teacher_bob")

        # Authenticate with username
        auth_user = self.auth_manager.authenticate("teacher_bob", "securePass123")
        self.assertIsNotNone(auth_user)

        # Authenticate with email
        auth_by_email = self.auth_manager.authenticate("bob@school.edu", "securePass123")
        self.assertIsNotNone(auth_by_email)

        # Wrong password
        self.assertIsNone(self.auth_manager.authenticate("teacher_bob", "wrongPass"))

        # Unknown user
        self.assertIsNone(self.auth_manager.authenticate("ghost", "pass"))

    def test_register_duplicate_username_raises_error(self) -> None:
        self.auth_manager.register("john_doe", "john@school.edu", "pass1234")
        with self.assertRaises(ValueError) as ctx:
            self.auth_manager.register("john_doe", "another@school.edu", "pass1234")
        self.assertIn("already taken", str(ctx.exception))

    def test_register_duplicate_email_raises_error(self) -> None:
        self.auth_manager.register("user_one", "same@school.edu", "pass1234")
        with self.assertRaises(ValueError) as ctx:
            self.auth_manager.register("user_two", "same@school.edu", "pass1234")
        self.assertIn("already registered", str(ctx.exception))

    def test_register_invalid_inputs(self) -> None:
        # Short username
        with self.assertRaises(ValueError):
            self.auth_manager.register("ab", "ab@school.edu", "pass1234")

        # Invalid characters in username
        with self.assertRaises(ValueError):
            self.auth_manager.register("user name!", "ab@school.edu", "pass1234")

        # Invalid email
        with self.assertRaises(ValueError):
            self.auth_manager.register("user_abc", "not-email", "pass1234")

        # Short password (< 6)
        with self.assertRaises(ValueError):
            self.auth_manager.register("user_abc", "abc@school.edu", "12345")

    def test_session_lifecycle(self) -> None:
        admin = self.auth_manager.authenticate("admin", "admin123")
        token = self.auth_manager.create_session(admin)
        self.assertEqual(len(token), 64)

        user_from_token = self.auth_manager.get_user_by_token(token)
        self.assertIsNotNone(user_from_token)
        self.assertEqual(user_from_token.username, "admin")

        # Logout
        self.assertTrue(self.auth_manager.logout(token))
        self.assertIsNone(self.auth_manager.get_user_by_token(token))

    def test_api_signup_endpoint(self) -> None:
        res = self.client.post("/api/auth/signup", json={
            "username": "sarah_staff",
            "email": "sarah@school.edu",
            "password": "staffPassword99",
            "role": "staff"
        })
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertIn("token", data)
        self.assertEqual(data["user"]["username"], "sarah_staff")

    def test_api_login_endpoint(self) -> None:
        res = self.client.post("/api/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("token", data)
        self.assertEqual(data["user"]["role"], "admin")

    def test_api_login_invalid_credentials(self) -> None:
        res = self.client.post("/api/auth/login", json={
            "username": "admin",
            "password": "wrongPassword"
        })
        self.assertEqual(res.status_code, 401)

    def test_access_restriction_unauthenticated_requests(self) -> None:
        # Requesting /api/students without Authorization header returns 401
        res = self.client.get("/api/students")
        self.assertEqual(res.status_code, 401)
        self.assertIn("Authentication required", res.json()["detail"])

        # POST without token returns 401
        res_post = self.client.post("/api/students", json={
            "student_id": "S999", "name": "Hack", "age": 20, "email": "h@ex.com", "course": "CS", "grade": 50.0
        })
        self.assertEqual(res_post.status_code, 401)

    def test_access_granted_with_valid_token(self) -> None:
        login_res = self.client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
        token = login_res.json()["token"]

        headers = {"Authorization": f"Bearer {token}"}
        res = self.client.get("/api/students", headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json()), 1)

    def test_api_logout_endpoint(self) -> None:
        login_res = self.client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
        token = login_res.json()["token"]

        # Log out
        res = self.client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(res.status_code, 200)

        # After logout, token is rejected
        res2 = self.client.get("/api/students", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(res2.status_code, 401)


if __name__ == "__main__":
    unittest.main()
