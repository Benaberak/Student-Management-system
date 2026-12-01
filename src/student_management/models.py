"""Data models for the Student Management System."""

from __future__ import annotations
from dataclasses import dataclass, asdict
import re
from typing import Any, Dict

EMAIL_REGEX = re.compile(r"^[\w\.\+\-]+@[a-zA-Z0-9\-]+(\.[a-zA-Z0-9\-]+)+$")


@dataclass
class Student:
    """Represents a student record."""

    student_id: str
    name: str
    age: int
    email: str
    course: str
    grade: float

    def __post_init__(self) -> None:
        """Validate and normalize student attributes after initialization."""
        self.student_id = str(self.student_id).strip()
        self.name = str(self.name).strip()
        self.course = str(self.course).strip()
        self.email = str(self.email).strip()

        self._validate()

    def _validate(self) -> None:
        """Ensure all fields conform to business rules."""
        if not self.student_id:
            raise ValueError("Student ID cannot be empty.")

        if not self.name:
            raise ValueError("Student name cannot be empty.")

        try:
            self.age = int(self.age)
        except (ValueError, TypeError):
            raise ValueError(f"Age must be a valid integer, got: {self.age}")

        if not (1 <= self.age <= 120):
            raise ValueError(f"Age must be between 1 and 120, got: {self.age}")

        if not self.email or not EMAIL_REGEX.match(self.email):
            raise ValueError(f"Invalid email address: '{self.email}'")

        if not self.course:
            raise ValueError("Course cannot be empty.")

        try:
            self.grade = float(self.grade)
        except (ValueError, TypeError):
            raise ValueError(f"Grade must be a valid number, got: {self.grade}")

        if not (0.0 <= self.grade <= 100.0):
            raise ValueError(f"Grade must be between 0.0 and 100.0, got: {self.grade}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert the Student instance to a dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Student:
        """Create a Student instance from a dictionary.

        Args:
            data: Dictionary containing student attributes.

        Returns:
            A validated Student instance.

        Raises:
            ValueError: If required fields are missing or values are invalid.
        """
        required_keys = {"student_id", "name", "age", "email", "course", "grade"}
        missing = required_keys - data.keys()
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(sorted(missing))}")

        return cls(
            student_id=data["student_id"],
            name=data["name"],
            age=data["age"],
            email=data["email"],
            course=data["course"],
            grade=data["grade"],
        )

    def update(self, **kwargs: Any) -> None:
        """Update student fields with validation.

        Args:
            **kwargs: Field name and new value pairs.

        Raises:
            KeyError: If an unknown field is provided.
            ValueError: If validation fails.
        """
        valid_fields = {"name", "age", "email", "course", "grade"}
        if "student_id" in kwargs:
            raise ValueError("Student ID cannot be modified.")

        for key in kwargs:
            if key not in valid_fields:
                raise KeyError(f"Cannot update unknown field: '{key}'")

        # Create temporary copies to validate before applying
        updated_values = {
            "name": kwargs.get("name", self.name),
            "age": kwargs.get("age", self.age),
            "email": kwargs.get("email", self.email),
            "course": kwargs.get("course", self.course),
            "grade": kwargs.get("grade", self.grade),
        }

        # Validate with a trial student object
        Student(
            student_id=self.student_id,
            name=updated_values["name"],
            age=updated_values["age"],
            email=updated_values["email"],
            course=updated_values["course"],
            grade=updated_values["grade"],
        )

        # Apply updates
        for key, value in kwargs.items():
            setattr(self, key, value)
        self.__post_init__()
