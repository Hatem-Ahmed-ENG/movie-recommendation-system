from __future__ import annotations

from typing import Iterable, Optional

from data_manager import add_user, get_user_by_credentials, user_exists


ADMIN_KEY = "ADMIN2026"


def register_user(user_id: str, name: str, password: str, preferred_genres: Iterable[str]) -> tuple[bool, str]:
    if not user_id.strip() or not name.strip() or not password.strip():
        return False, "User ID, name, and password are required."

    if user_exists(user_id):
        return False, "That user ID already exists. Please choose another one."

    add_user(user_id.strip(), name.strip(), password.strip(), preferred_genres)
    return True, "Registration successful. You can now log in."


def login_user(user_id: str, password: str) -> Optional[dict]:
    record = get_user_by_credentials(user_id.strip(), password.strip())
    if record is None:
        return None

    genres = [genre.strip() for genre in str(record["preferred_genres"]).split(",") if genre.strip()]
    return {
        "user_id": str(record["user_id"]),
        "name": str(record["name"]),
        "preferred_genres": genres,
    }


def login_admin(key: str) -> bool:
    return key.strip() == ADMIN_KEY
