# Student Management System

A clean, modular Python application to manage student records with JSON file persistence, interactive CLI, and comprehensive unit tests.

## Features

- **Add Student**: Add new student with unique ID, full name, age, email address, course/program, and grade.
- **View Students**: Displays all registered students in a neat, aligned ASCII table.
- **Search by ID**: Rapidly locate student records by their unique identifier.
- **Update Records**: Interactively update one or multiple fields while preserving unchanged values.
- **Delete Records**: Remove a student record with safety confirmation.
- **JSON File Persistence**: Automatically or manually persists all records into `data/students.json` using atomic file writes to prevent data corruption.
- **Input Validation**: Validates ages (1-120), email formats, grade boundaries (0.0-100.0), and enforces unique student IDs.

---

## Project Structure

```text
student_management_system/
├── README.md
├── requirements.txt
├── main.py                     # Application entry point
├── data/
│   └── students.json           # Persistent JSON storage
├── src/
│   └── student_management/
│       ├── __init__.py         # Package exports
│       ├── models.py           # Student dataclass & validation logic
│       ├── storage.py          # Atomic JSON file I/O layer
│       ├── manager.py          # StudentManager CRUD business logic
│       └── cli.py              # Interactive console interface
└── tests/
    ├── __init__.py
    ├── test_models.py          # Tests for Student model & validation
    ├── test_storage.py         # Tests for JSON storage & error handling
    └── test_manager.py         # Tests for manager CRUD operations
```

---

## Getting Started

### Prerequisites

- Python 3.10 or higher.
- No external packages required (uses standard library modules: `dataclasses`, `json`, `pathlib`, `unittest`).

### Running the Application

From the `student_management_system` directory:

```bash
python main.py
```

To specify a custom JSON storage path:

```bash
python main.py --data-file "path/to/custom_students.json"
```

---

## Running the Automated Tests

Run the test suite using Python's built-in `unittest` runner:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## Example JSON Data Format

Records are stored in `data/students.json` as an array of JSON objects:

```json
[
  {
    "student_id": "S101",
    "name": "Alice Johnson",
    "age": 20,
    "email": "alice.johnson@example.com",
    "course": "Computer Science",
    "grade": 92.5
  }
]
```
