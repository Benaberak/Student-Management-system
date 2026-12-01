"""Manager layer handling student business logic and operations."""

from typing import Any, Dict, List, Optional
from .models import Student
from .storage import JSONStorage


class StudentManager:
    """Manages collection of students, providing CRUD and persistence operations."""

    def __init__(self, storage: Optional[JSONStorage] = None) -> None:
        """Initialize the manager with optional persistent storage.

        Args:
            storage: Optional JSONStorage instance for data persistence.
        """
        self.storage = storage
        self._students: Dict[str, Student] = {}

    def add_student(self, student: Student) -> Student:
        """Add a new student to the system.

        Args:
            student: Student instance to add.

        Returns:
            The added Student.

        Raises:
            ValueError: If a student with the same ID already exists.
        """
        student_id = student.student_id
        if self.get_student(student_id) is not None:
            raise ValueError(f"Student with ID '{student_id}' already exists.")

        self._students[student_id] = student
        return student

    def get_student(self, student_id: str) -> Optional[Student]:
        """Retrieve a student by their unique ID.

        Args:
            student_id: The ID of the student to look up.

        Returns:
            The Student instance if found, or None.
        """
        clean_id = str(student_id).strip()
        if clean_id in self._students:
            return self._students[clean_id]

        clean_id_lower = clean_id.lower()
        for sid, student in self._students.items():
            if sid.lower() == clean_id_lower:
                return student
        return None

    def search_by_id(self, student_id: str) -> Optional[Student]:
        """Search for a student by ID.

        Args:
            student_id: The student ID to find.

        Returns:
            The Student instance if found, or None.
        """
        return self.get_student(student_id)

    def get_all_students(self, sort_by: str = "id") -> List[Student]:
        """Get all registered students, sorted.

        Args:
            sort_by: Attribute to sort by ('id' or 'name'). Defaults to 'id'.

        Returns:
            List of Student instances.
        """
        students = list(self._students.values())
        if sort_by == "name":
            return sorted(students, key=lambda s: s.name.lower())
        return sorted(students, key=lambda s: s.student_id.lower())

    def update_student(self, student_id: str, **updates: Any) -> Student:
        """Update an existing student's record.

        Args:
            student_id: The ID of the student to update.
            **updates: Keyword arguments of fields to update.

        Returns:
            The updated Student instance.

        Raises:
            KeyError: If the student does not exist or unknown field is passed.
            ValueError: If the updated values fail validation.
        """
        clean_id = str(student_id).strip()
        student = self.get_student(clean_id)
        if student is None:
            raise KeyError(f"Student with ID '{clean_id}' not found.")

        student.update(**updates)
        return student

    def delete_student(self, student_id: str) -> bool:
        """Delete a student record by ID.

        Args:
            student_id: The ID of the student to delete.

        Returns:
            True if deletion was successful.

        Raises:
            KeyError: If the student does not exist.
        """
        student = self.get_student(student_id)
        if student is None:
            raise KeyError(f"Student with ID '{student_id}' not found.")

        del self._students[student.student_id]
        return True

    def count(self) -> int:
        """Return the total number of students currently managed."""
        return len(self._students)

    def save(self) -> None:
        """Persist in-memory student records to storage.

        Raises:
            RuntimeError: If storage is not configured.
        """
        if self.storage is None:
            raise RuntimeError("Cannot save: No storage adapter configured.")

        records = [student.to_dict() for student in self.get_all_students()]
        self.storage.save(records)

    def load(self) -> None:
        """Load student records from storage into memory.

        Raises:
            RuntimeError: If storage is not configured.
            ValueError: If stored records are malformed.
        """
        if self.storage is None:
            raise RuntimeError("Cannot load: No storage adapter configured.")

        raw_records = self.storage.load()
        new_students: Dict[str, Student] = {}
        for record in raw_records:
            student = Student.from_dict(record)
            if student.student_id in new_students:
                raise ValueError(
                    f"Duplicate student ID '{student.student_id}' found in storage."
                )
            new_students[student.student_id] = student

        self._students = new_students
