"""Authentication and user management for the Student Management System.

Provides simple, secure password hashing (PBKDF2-HMAC-SHA256) and session token management
using only standard library Python modules (hashlib, secrets, json).
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import secrets
from typing import Any, Dict, List, Optional
from .storage import JSONStorage

EMAIL_REGEX = re.compile(r"^[\w\.\+\-]+@[a-zA-Z0-9\-]+(\.[a-zA-Z0-9\-]+)+$")


@dataclass
class User:
    """Represents a system user account."""
    username: str
    email: str
    password_hash: str
    salt: str
    role: str = "staff"  # "admin" or "staff"
    created_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary for JSON persistence."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        """Instantiate user from stored dictionary."""
        return cls(
            username=data["username"],
            email=data["email"],
            password_hash=data["password_hash"],
            salt=data["salt"],
            role=data.get("role", "staff"),
            created_at=data.get("created_at", ""),
        )

    def to_public_dict(self) -> Dict[str, Any]:
        """Return public representation without password hash or salt."""
        return {
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at,
        }


def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random salt."""
    if salt is None:
        salt = secrets.token_hex(16)
    
    key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations=100_000,
    )
    return key.hex(), salt


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Verify password against stored hash using timing-safe comparison."""
    computed_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(computed_hash, stored_hash)


class AuthManager:
    """Handles user accounts, authentication, and session tokens."""

    def __init__(self, storage: Optional[JSONStorage] = None) -> None:
        self.storage = storage
        self._users: Dict[str, User] = {}
        self._sessions: Dict[str, str] = {}  # token -> username

        self.load()

    def load(self) -> None:
        """Load users from storage. Seeds default admin if file is empty."""
        if not self.storage:
            return

        raw_users = self.storage.load()
        self._users.clear()

        for u in raw_users:
            user = User.from_dict(u)
            self._users[user.username.lower()] = user

        # If no users exist, create default admin account (admin / admin123)
        if not self._users:
            self.register("admin", "admin@edutrack.local", "admin123", role="admin")

    def save(self) -> None:
        """Persist users to JSON storage."""
        if not self.storage:
            return
        records = [user.to_dict() for user in self._users.values()]
        self.storage.save(records)

    def register(
        self, username: str, email: str, password: str, role: str = "staff"
    ) -> User:
        """Register a new user account."""
        username = username.strip()
        email = email.strip()

        if len(username) < 3:
            raise ValueError("Username must be at least 3 characters long.")
        if not re.match(r"^[a-zA-Z0-9_-]+$", username):
            raise ValueError("Username can only contain letters, numbers, underscores, and hyphens.")
        if not EMAIL_REGEX.match(email):
            raise ValueError(f"Invalid email address: '{email}'")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long.")
        if role not in ("admin", "staff"):
            role = "staff"

        key = username.lower()
        if key in self._users:
            raise ValueError(f"Username '{username}' is already taken.")

        # Check if email is already registered
        for existing in self._users.values():
            if existing.email.lower() == email.lower():
                raise ValueError(f"Email '{email}' is already registered.")

        pwd_hash, salt = hash_password(password)
        now_iso = datetime.now(timezone.utc).isoformat()

        user = User(
            username=username,
            email=email,
            password_hash=pwd_hash,
            salt=salt,
            role=role,
            created_at=now_iso,
        )
        self._users[key] = user
        self.save()
        return user

    def authenticate(self, username_or_email: str, password: str) -> Optional[User]:
        """Authenticate user by username or email. Returns User if valid, else None."""
        identifier = username_or_email.strip().lower()

        # Find user by username or email
        user: Optional[User] = self._users.get(identifier)
        if not user:
            for u in self._users.values():
                if u.email.lower() == identifier:
                    user = u
                    break

        if not user:
            return None

        if verify_password(password, user.password_hash, user.salt):
            return user
        return None

    def create_session(self, user: User) -> str:
        """Generate a random 64-character session token for the user."""
        token = secrets.token_hex(32)
        self._sessions[token] = user.username.lower()
        return token

    def get_user_by_token(self, token: str) -> Optional[User]:
        """Retrieve user for an active session token."""
        username = self._sessions.get(token)
        if not username:
            return None
        return self._users.get(username)

    def logout(self, token: str) -> bool:
        """Invalidate session token."""
        if token in self._sessions:
            del self._sessions[token]
            return True
        return False
