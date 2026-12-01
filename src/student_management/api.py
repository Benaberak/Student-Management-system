"""FastAPI REST API routes and application factory for Student Management System."""

from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Header, HTTPException, Query, status, Depends
from pydantic import BaseModel, Field

from .models import Student
from .manager import StudentManager
from .auth import AuthManager, User


class StudentCreate(BaseModel):
    """Schema for creating a new student."""
    student_id: str = Field(..., description="Unique student identifier")
    name: str = Field(..., min_length=1, description="Full name of student")
    age: int = Field(..., ge=1, le=120, description="Age between 1 and 120")
    email: str = Field(..., description="Valid email address")
    course: str = Field(..., min_length=1, description="Course or program name")
    grade: float = Field(..., ge=0.0, le=100.0, description="Grade between 0.0 and 100.0")


class StudentUpdate(BaseModel):
    """Schema for updating an existing student."""
    name: Optional[str] = Field(None, min_length=1)
    age: Optional[int] = Field(None, ge=1, le=120)
    email: Optional[str] = None
    course: Optional[str] = Field(None, min_length=1)
    grade: Optional[float] = Field(None, ge=0.0, le=100.0)


class UserSignUp(BaseModel):
    """Schema for registering a new user."""
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(...)
    password: str = Field(..., min_length=6)
    role: str = Field("staff", description="User role ('admin' or 'staff')")


class UserLogin(BaseModel):
    """Schema for authenticating an existing user."""
    username: str = Field(..., description="Username or email")
    password: str = Field(...)


def create_api_app(
    manager: StudentManager, auth_manager: Optional[AuthManager] = None
) -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Student Management System API",
        version="1.0.0",
        description="RESTful API for managing student records with user authentication.",
    )

    def get_current_user(
        authorization: Optional[str] = Header(None),
        x_auth_token: Optional[str] = Header(None),
    ) -> Optional[User]:
        """Dependency to authenticate requests via session token."""
        if not auth_manager:
            return None

        token = None
        if authorization:
            parts = authorization.split()
            if len(parts) == 2 and parts[0].lower() == "bearer":
                token = parts[1]
            elif len(parts) == 1:
                token = parts[0]
        elif x_auth_token:
            token = x_auth_token

        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required. Please sign in.",
            )

        user = auth_manager.get_user_by_token(token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session. Please sign in again.",
            )
        return user

    # ----------------------------------------------------
    # Authentication Endpoints
    # ----------------------------------------------------

    @app.post("/api/auth/signup", status_code=status.HTTP_201_CREATED)
    def signup(payload: UserSignUp) -> Dict[str, Any]:
        if not auth_manager:
            raise HTTPException(status_code=500, detail="Authentication manager not configured.")

        try:
            user = auth_manager.register(
                username=payload.username,
                email=payload.email,
                password=payload.password,
                role=payload.role,
            )
            token = auth_manager.create_session(user)
            return {"token": token, "user": user.to_public_dict()}
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    @app.post("/api/auth/login")
    def login(payload: UserLogin) -> Dict[str, Any]:
        if not auth_manager:
            raise HTTPException(status_code=500, detail="Authentication manager not configured.")

        user = auth_manager.authenticate(payload.username, payload.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username/email or password.",
            )

        token = auth_manager.create_session(user)
        return {"token": token, "user": user.to_public_dict()}

    @app.post("/api/auth/logout")
    def logout(
        authorization: Optional[str] = Header(None),
        x_auth_token: Optional[str] = Header(None),
    ) -> Dict[str, Any]:
        if not auth_manager:
            return {"success": True}

        token = None
        if authorization and "bearer " in authorization.lower():
            token = authorization.split()[1]
        elif x_auth_token:
            token = x_auth_token

        if token:
            auth_manager.logout(token)
        return {"success": True, "message": "Logged out successfully."}

    @app.get("/api/auth/me")
    def get_me(user: Optional[User] = Depends(get_current_user)) -> Dict[str, Any]:
        if user:
            return user.to_public_dict()
        return {"username": "anonymous", "role": "admin"}

    # ----------------------------------------------------
    # Student Records Endpoints (Protected)
    # ----------------------------------------------------

    @app.get("/api/students", response_model=List[Dict[str, Any]])
    def get_students(
        q: Optional[str] = Query(None, description="Search query across ID, Name, Email, Course"),
        course: Optional[str] = Query(None, description="Filter by course"),
        sort_by: str = Query("id", description="Sort by 'id', 'name', 'grade', or 'age'"),
        order: str = Query("asc", description="Sort direction ('asc' or 'desc')"),
        _current_user: Optional[User] = Depends(get_current_user),
    ) -> List[Dict[str, Any]]:
        students = manager.get_all_students()

        # Filter by search query
        if q:
            query_lower = q.strip().lower()
            students = [
                s for s in students
                if query_lower in s.student_id.lower()
                or query_lower in s.name.lower()
                or query_lower in s.email.lower()
                or query_lower in s.course.lower()
            ]

        # Filter by course
        if course:
            course_lower = course.strip().lower()
            students = [s for s in students if s.course.lower() == course_lower]

        # Sort
        reverse = order.lower() == "desc"
        if sort_by == "name":
            students.sort(key=lambda s: s.name.lower(), reverse=reverse)
        elif sort_by == "grade":
            students.sort(key=lambda s: s.grade, reverse=reverse)
        elif sort_by == "age":
            students.sort(key=lambda s: s.age, reverse=reverse)
        else:
            students.sort(key=lambda s: s.student_id.lower(), reverse=reverse)

        return [s.to_dict() for s in students]

    @app.get("/api/students/{student_id}", response_model=Dict[str, Any])
    def get_student(
        student_id: str, _current_user: Optional[User] = Depends(get_current_user)
    ) -> Dict[str, Any]:
        student = manager.get_student(student_id)
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student with ID '{student_id}' not found.",
            )
        return student.to_dict()

    @app.post("/api/students", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
    def create_student(
        payload: StudentCreate, _current_user: Optional[User] = Depends(get_current_user)
    ) -> Dict[str, Any]:
        # Check duplicate
        if manager.get_student(payload.student_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Student with ID '{payload.student_id}' already exists.",
            )

        try:
            student = Student(
                student_id=payload.student_id,
                name=payload.name,
                age=payload.age,
                email=payload.email,
                course=payload.course,
                grade=payload.grade,
            )
            manager.add_student(student)
            if manager.storage:
                manager.save()
            return student.to_dict()
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )

    @app.put("/api/students/{student_id}", response_model=Dict[str, Any])
    def update_student(
        student_id: str,
        payload: StudentUpdate,
        _current_user: Optional[User] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        updates = {k: v for k, v in payload.model_dump().items() if v is not None}
        if not updates:
            student = manager.get_student(student_id)
            if not student:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Student with ID '{student_id}' not found.",
                )
            return student.to_dict()

        try:
            updated = manager.update_student(student_id, **updates)
            if manager.storage:
                manager.save()
            return updated.to_dict()
        except KeyError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student with ID '{student_id}' not found.",
            )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )

    @app.delete("/api/students/{student_id}", response_model=Dict[str, Any])
    def delete_student(
        student_id: str, _current_user: Optional[User] = Depends(get_current_user)
    ) -> Dict[str, Any]:
        try:
            manager.delete_student(student_id)
            if manager.storage:
                manager.save()
            return {"success": True, "message": f"Student '{student_id}' deleted successfully."}
        except KeyError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student with ID '{student_id}' not found.",
            )

    @app.get("/api/stats", response_model=Dict[str, Any])
    def get_stats(_current_user: Optional[User] = Depends(get_current_user)) -> Dict[str, Any]:
        students = manager.get_all_students()
        total = len(students)
        if total == 0:
            return {
                "total": 0,
                "average_grade": 0.0,
                "highest_grade": 0.0,
                "top_student": None,
                "courses_count": 0,
                "courses": [],
            }

        grades = [s.grade for s in students]
        avg_grade = sum(grades) / total
        top_student = max(students, key=lambda s: s.grade)

        courses_dict: Dict[str, int] = {}
        for s in students:
            courses_dict[s.course] = courses_dict.get(s.course, 0) + 1

        courses_list = [
            {"name": c, "count": count} for c, count in sorted(courses_dict.items())
        ]

        return {
            "total": total,
            "average_grade": round(avg_grade, 2),
            "highest_grade": round(top_student.grade, 2),
            "top_student": {
                "student_id": top_student.student_id,
                "name": top_student.name,
                "grade": top_student.grade,
                "course": top_student.course,
            },
            "courses_count": len(courses_dict),
            "courses": courses_list,
        }

    return app
