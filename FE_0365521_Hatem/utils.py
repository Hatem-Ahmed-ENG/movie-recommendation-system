from __future__ import annotations

from datetime import datetime


def generate_id(prefix: str, existing_count: int) -> str:
    return f"{prefix}{existing_count + 1:03d}"


def now_string() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
