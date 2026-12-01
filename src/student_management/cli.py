"""Interactive Command Line Interface for Student Management System."""

import sys
from typing import Optional
from .models import Student
from .manager import StudentManager


class StudentCLI:
    """Console UI for interacting with the Student Management System."""

    def __init__(self, manager: StudentManager) -> None:
        """Initialize CLI with a StudentManager instance."""
        self.manager = manager

    def run(self) -> None:
        """Start the interactive CLI main loop."""
        print("\n==========================================")
        print(" Welcome to the Student Management System ")
        print("==========================================")

        try:
            while True:
                self._display_menu()
                choice = input("\nEnter your choice (1-8): ").strip()

                if choice == "1":
                    self._add_student_flow()
                elif choice == "2":
                    self._view_students_flow()
                elif choice == "3":
                    self._search_student_flow()
                elif choice == "4":
                    self._update_student_flow()
                elif choice == "5":
                    self._delete_student_flow()
                elif choice == "6":
                    self._save_flow()
                elif choice == "7":
                    self._load_flow()
                elif choice == "8":
                    self._exit_flow()
                    break
                else:
                    print("[!] Invalid option. Please enter a number between 1 and 8.")
        except (KeyboardInterrupt, EOFError):
            print("\n\n[i] Operation interrupted. Exiting Student Management System. Goodbye!")

    def _display_menu(self) -> None:
        """Render the main menu choices."""
        print("\n---------------- Main Menu ----------------")
        print("1. Add New Student")
        print("2. View All Students")
        print("3. Search Student by ID")
        print("4. Update Student Record")
        print("5. Delete Student Record")
        print("6. Save Records to JSON")
        print("7. Reload Records from JSON")
        print("8. Exit")
        print("-------------------------------------------")

    def _add_student_flow(self) -> None:
        """Interactive flow to add a student."""
        print("\n--- Add New Student ---")
        student_id = input("Enter Student ID: ").strip()
        if not student_id:
            print("[!] Student ID cannot be empty.")
            return

        if self.manager.get_student(student_id):
            print(f"[!] A student with ID '{student_id}' already exists.")
            return

        name = input("Enter Full Name: ").strip()
        if not name:
            print("[!] Name cannot be empty.")
            return

        age_str = input("Enter Age: ").strip()
        try:
            age = int(age_str)
        except ValueError:
            print("[!] Age must be a valid integer.")
            return

        email = input("Enter Email: ").strip()
        course = input("Enter Course/Program: ").strip()

        grade_str = input("Enter Grade (0.0 - 100.0): ").strip()
        try:
            grade = float(grade_str)
        except ValueError:
            print("[!] Grade must be a valid number.")
            return

        try:
            student = Student(
                student_id=student_id,
                name=name,
                age=age,
                email=email,
                course=course,
                grade=grade,
            )
            self.manager.add_student(student)
            print(f"[+] Student '{name}' (ID: {student_id}) successfully added!")
        except ValueError as e:
            print(f"[!] Validation Error: {e}")

    def _view_students_flow(self) -> None:
        """Display all students in a formatted ASCII table."""
        students = self.manager.get_all_students()
        if not students:
            print("\n[i] No student records found in the system.")
            return

        print(f"\n--- Registered Students (Total: {len(students)}) ---")
        self._print_students_table(students)

    def _search_student_flow(self) -> None:
        """Search and display details for a student ID."""
        print("\n--- Search Student by ID ---")
        student_id = input("Enter Student ID to search: ").strip()
        if not student_id:
            print("[!] Student ID cannot be empty.")
            return

        student = self.manager.search_by_id(student_id)
        if not student:
            print(f"[!] No student found with ID '{student_id}'.")
            return

        print("\n--- Student Details ---")
        print(f"  ID:     {student.student_id}")
        print(f"  Name:   {student.name}")
        print(f"  Age:    {student.age}")
        print(f"  Email:  {student.email}")
        print(f"  Course: {student.course}")
        print(f"  Grade:  {student.grade:.2f}")
        print("-----------------------")

    def _update_student_flow(self) -> None:
        """Interactive flow to update student details."""
        print("\n--- Update Student Record ---")
        student_id = input("Enter Student ID to update: ").strip()
        student = self.manager.get_student(student_id)
        if not student:
            print(f"[!] No student found with ID '{student_id}'.")
            return

        print(f"\nUpdating student: {student.name} (ID: {student.student_id})")
        print("(Press Enter to keep current value)")

        name_in = input(f"New Name [{student.name}]: ").strip()
        age_in = input(f"New Age [{student.age}]: ").strip()
        email_in = input(f"New Email [{student.email}]: ").strip()
        course_in = input(f"New Course [{student.course}]: ").strip()
        grade_in = input(f"New Grade [{student.grade:.2f}]: ").strip()

        updates = {}
        if name_in:
            updates["name"] = name_in
        if age_in:
            try:
                updates["age"] = int(age_in)
            except ValueError:
                print("[!] Invalid age entered. Update canceled.")
                return
        if email_in:
            updates["email"] = email_in
        if course_in:
            updates["course"] = course_in
        if grade_in:
            try:
                updates["grade"] = float(grade_in)
            except ValueError:
                print("[!] Invalid grade entered. Update canceled.")
                return

        if not updates:
            print("[i] No changes requested.")
            return

        try:
            self.manager.update_student(student_id, **updates)
            print(f"[+] Student record for ID '{student_id}' updated successfully.")
        except (ValueError, KeyError) as e:
            print(f"[!] Update Error: {e}")

    def _delete_student_flow(self) -> None:
        """Flow to delete a student with confirmation."""
        print("\n--- Delete Student Record ---")
        student_id = input("Enter Student ID to delete: ").strip()
        student = self.manager.get_student(student_id)
        if not student:
            print(f"[!] No student found with ID '{student_id}'.")
            return

        confirm = input(
            f"Are you sure you want to delete '{student.name}' (ID: {student.student_id})? (y/n): "
        ).strip().lower()

        if confirm in ("y", "yes"):
            self.manager.delete_student(student_id)
            print(f"[+] Student ID '{student_id}' successfully deleted.")
        else:
            print("[i] Deletion canceled.")

    def _save_flow(self) -> None:
        """Save data to the configured JSON file."""
        if not self.manager.storage:
            print("[!] No storage file configured.")
            return

        try:
            self.manager.save()
            print(f"[+] Records saved successfully to '{self.manager.storage.filepath}'.")
        except Exception as e:
            print(f"[!] Error saving records: {e}")

    def _load_flow(self) -> None:
        """Reload data from the configured JSON file."""
        if not self.manager.storage:
            print("[!] No storage file configured.")
            return

        try:
            self.manager.load()
            print(
                f"[+] Records loaded successfully ({self.manager.count()} students in memory)."
            )
        except Exception as e:
            print(f"[!] Error loading records: {e}")

    def _exit_flow(self) -> None:
        """Exit handling, giving option to save unsaved changes."""
        if self.manager.storage:
            choice = input("Do you want to save current records before exiting? (y/n): ").strip().lower()
            if choice in ("y", "yes"):
                try:
                    self.manager.save()
                    print(f"[+] Saved records to '{self.manager.storage.filepath}'.")
                except Exception as e:
                    print(f"[!] Failed to save records: {e}")

        print("\nThank you for using the Student Management System. Goodbye!")

    @staticmethod
    def _print_students_table(students: list[Student]) -> None:
        """Print students in a formatted tabular layout."""
        header_id = "ID"
        header_name = "Name"
        header_age = "Age"
        header_email = "Email"
        header_course = "Course"
        header_grade = "Grade"

        w_id = max(len(header_id), max((len(s.student_id) for s in students), default=0))
        w_name = max(len(header_name), max((len(s.name) for s in students), default=0))
        w_age = max(len(header_age), max((len(str(s.age)) for s in students), default=0))
        w_email = max(len(header_email), max((len(s.email) for s in students), default=0))
        w_course = max(len(header_course), max((len(s.course) for s in students), default=0))
        w_grade = max(len(header_grade), max((len(f"{s.grade:.2f}") for s in students), default=0))

        # Format string
        row_fmt = f"| {{:<{w_id}}} | {{:<{w_name}}} | {{:>{w_age}}} | {{:<{w_email}}} | {{:<{w_course}}} | {{:>{w_grade}}} |"
        separator = f"+-{'-' * w_id}-+-{'-' * w_name}-+-{'-' * w_age}-+-{'-' * w_email}-+-{'-' * w_course}-+-{'-' * w_grade}-+"

        print(separator)
        print(row_fmt.format(header_id, header_name, header_age, header_email, header_course, header_grade))
        print(separator)
        for s in students:
            print(row_fmt.format(s.student_id, s.name, s.age, s.email, s.course, f"{s.grade:.2f}"))
        print(separator)
