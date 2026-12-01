"""Automated demonstration script for the Student Management System.

Demonstrates all core features programmatically:
- Viewing all students
- Searching by ID (including case-insensitivity)
- Adding a new student with validation
- Updating a student's fields
- Deleting a student
- Persisting and reloading JSON data
"""

from pathlib import Path
import sys
import tempfile

# Ensure src is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from student_management.models import Student
from student_management.storage import JSONStorage
from student_management.manager import StudentManager
from student_management.cli import StudentCLI


def print_step(title: str) -> None:
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def run_demo() -> None:
    # Use a temporary directory for the demo so we don't overwrite production data
    with tempfile.TemporaryDirectory() as temp_dir:
        demo_json = Path(temp_dir) / "demo_students.json"

        # 1. Initialize Storage & Manager
        print_step("Step 1: Initializing Student Management System")
        storage = JSONStorage(demo_json)
        manager = StudentManager(storage=storage)
        print(f"[+] Storage configured at: {demo_json.name}")
        print(f"[+] Current student count: {manager.count()}")

        # 2. Add Students
        print_step("Step 2: Adding Students")
        students_to_add = [
            Student("S101", "Alice Johnson", 20, "alice@example.com", "Computer Science", 92.5),
            Student("S102", "Bob Smith", 22, "bob@example.com", "Mechanical Engineering", 84.0),
            Student("S103", "Carol Williams", 21, "carol@example.com", "Data Science", 88.75),
        ]
        for s in students_to_add:
            manager.add_student(s)
            print(f"  [+] Added: {s.student_id} - {s.name} ({s.course})")

        # 3. View All Students (Table)
        print_step("Step 3: Viewing All Students in System")
        StudentCLI._print_students_table(manager.get_all_students())

        # 4. Search by ID
        print_step("Step 4: Searching Student by ID ('s102' case-insensitive)")
        student = manager.search_by_id("s102")
        if student:
            print(f"  Found Student: {student.name}")
            print(f"    - ID:     {student.student_id}")
            print(f"    - Age:    {student.age}")
            print(f"    - Email:  {student.email}")
            print(f"    - Course: {student.course}")
            print(f"    - Grade:  {student.grade:.2f}")

        # 5. Update Student Record
        print_step("Step 5: Updating Bob's Grade and Course")
        print(f"  Before: {manager.get_student('S102').course}, Grade: {manager.get_student('S102').grade}")
        manager.update_student("s102", course="Robotics Engineering", grade=91.5)
        print(f"  After:  {manager.get_student('S102').course}, Grade: {manager.get_student('S102').grade}")

        # 6. Save to JSON
        print_step("Step 6: Saving Data to JSON File")
        manager.save()
        print(f"[+] Saved successfully. File size: {demo_json.stat().st_size} bytes")

        # 7. Reload into a Fresh Manager Instance
        print_step("Step 7: Reloading from JSON File into New Manager")
        new_manager = StudentManager(storage=storage)
        new_manager.load()
        print(f"[+] Loaded {new_manager.count()} students successfully:")
        StudentCLI._print_students_table(new_manager.get_all_students())

        # 8. Delete a Student
        print_step("Step 8: Deleting Student Record ('S103')")
        new_manager.delete_student("S103")
        print(f"[+] Student S103 deleted. Remaining count: {new_manager.count()}")
        StudentCLI._print_students_table(new_manager.get_all_students())

        print_step("Demo Completed Successfully!")


if __name__ == "__main__":
    run_demo()
