from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_FILE = DATA_DIR / "mrs.db"
MOVIES_FILE = DATA_DIR / "movies.csv"
USERS_FILE = DATA_DIR / "users.csv"
RATINGS_FILE = DATA_DIR / "ratings.csv"
WATCH_HISTORY_FILE = DATA_DIR / "watch_history.csv"


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(exist_ok=True)


def get_connection() -> sqlite3.Connection:
    ensure_data_dir()
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS movies (
                movie_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                year INTEGER NOT NULL,
                description TEXT DEFAULT '',
                average_rating REAL DEFAULT 0,
                rating_count INTEGER DEFAULT 0,
                total_views INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                password TEXT NOT NULL,
                preferred_genres TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS ratings (
                rating_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                movie_id TEXT NOT NULL,
                rating REAL NOT NULL,
                rated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS watch_history (
                watch_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                movie_id TEXT NOT NULL,
                watched_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_ratings_user_id ON ratings(user_id);
            CREATE INDEX IF NOT EXISTS idx_ratings_movie_id ON ratings(movie_id);
            CREATE INDEX IF NOT EXISTS idx_watch_history_user_id ON watch_history(user_id);
            CREATE INDEX IF NOT EXISTS idx_watch_history_movie_id ON watch_history(movie_id);
            """
        )

    seed_database_if_empty()


def seed_database_if_empty() -> None:
    with get_connection() as connection:
        table_counts = {
            "movies": connection.execute("SELECT COUNT(*) FROM movies").fetchone()[0],
            "users": connection.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "ratings": connection.execute("SELECT COUNT(*) FROM ratings").fetchone()[0],
            "watch_history": connection.execute("SELECT COUNT(*) FROM watch_history").fetchone()[0],
        }

        if table_counts["movies"] == 0 and MOVIES_FILE.exists():
            pd.read_csv(MOVIES_FILE).to_sql("movies", connection, if_exists="append", index=False)
        if table_counts["users"] == 0 and USERS_FILE.exists():
            pd.read_csv(USERS_FILE).to_sql("users", connection, if_exists="append", index=False)
        if table_counts["ratings"] == 0 and RATINGS_FILE.exists():
            pd.read_csv(RATINGS_FILE).to_sql("ratings", connection, if_exists="append", index=False)
        if table_counts["watch_history"] == 0 and WATCH_HISTORY_FILE.exists():
            pd.read_csv(WATCH_HISTORY_FILE).to_sql("watch_history", connection, if_exists="append", index=False)


def _read_query(query: str, params: tuple = ()) -> pd.DataFrame:
    initialize_database()
    with get_connection() as connection:
        return pd.read_sql_query(query, connection, params=params)


def get_movies() -> pd.DataFrame:
    return _read_query("SELECT * FROM movies ORDER BY title")


def get_users() -> pd.DataFrame:
    return _read_query("SELECT * FROM users ORDER BY user_id")


def get_ratings() -> pd.DataFrame:
    return _read_query("SELECT * FROM ratings ORDER BY rated_at DESC")


def get_watch_history() -> pd.DataFrame:
    return _read_query("SELECT * FROM watch_history ORDER BY watched_at DESC")


def get_movie_by_id(movie_id: str) -> Optional[pd.Series]:
    movie = _read_query("SELECT * FROM movies WHERE movie_id = ?", (str(movie_id),))
    if movie.empty:
        return None
    return movie.iloc[0]


def add_user(user_id: str, name: str, password: str, preferred_genres: Iterable[str]) -> None:
    initialize_database()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO users (user_id, name, password, preferred_genres)
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                name,
                password,
                ",".join([genre.strip() for genre in preferred_genres if genre.strip()]),
            ),
        )
        connection.commit()


def user_exists(user_id: str) -> bool:
    initialize_database()
    with get_connection() as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM users WHERE user_id = ?",
            (str(user_id),),
        ).fetchone()[0]
    return count > 0


def get_user_by_credentials(user_id: str, password: str) -> Optional[pd.Series]:
    matched = _read_query(
        "SELECT * FROM users WHERE user_id = ? AND password = ?",
        (str(user_id), str(password)),
    )
    if matched.empty:
        return None
    return matched.iloc[0]


def add_rating_record(record: dict) -> None:
    initialize_database()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO ratings (rating_id, user_id, movie_id, rating, rated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                record["rating_id"],
                record["user_id"],
                record["movie_id"],
                record["rating"],
                record["rated_at"],
            ),
        )
        connection.commit()


def add_watch_record(record: dict) -> None:
    initialize_database()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO watch_history (watch_id, user_id, movie_id, watched_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                record["watch_id"],
                record["user_id"],
                record["movie_id"],
                record["watched_at"],
            ),
        )
        connection.commit()


def upsert_movie(movie_id: str, payload: dict) -> None:
    initialize_database()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO movies (
                movie_id,
                title,
                genre,
                year,
                description,
                average_rating,
                rating_count,
                total_views
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(movie_id) DO UPDATE SET
                title = excluded.title,
                genre = excluded.genre,
                year = excluded.year,
                description = excluded.description,
                average_rating = excluded.average_rating,
                rating_count = excluded.rating_count,
                total_views = excluded.total_views
            """,
            (
                movie_id,
                payload["title"],
                payload["genre"],
                payload["year"],
                payload.get("description", ""),
                payload.get("average_rating", 0.0),
                payload.get("rating_count", 0),
                payload.get("total_views", 0),
            ),
        )
        connection.commit()


def delete_movie(movie_id: str) -> None:
    initialize_database()
    with get_connection() as connection:
        connection.execute("DELETE FROM ratings WHERE movie_id = ?", (str(movie_id),))
        connection.execute("DELETE FROM watch_history WHERE movie_id = ?", (str(movie_id),))
        connection.execute("DELETE FROM movies WHERE movie_id = ?", (str(movie_id),))
        connection.commit()


def recalculate_movie_metrics(movie_id: str) -> None:
    initialize_database()
    with get_connection() as connection:
        rating_row = connection.execute(
            """
            SELECT
                COALESCE(ROUND(AVG(rating), 2), 0) AS average_rating,
                COUNT(*) AS rating_count
            FROM ratings
            WHERE movie_id = ?
            """,
            (str(movie_id),),
        ).fetchone()
        view_row = connection.execute(
            "SELECT COUNT(*) AS total_views FROM watch_history WHERE movie_id = ?",
            (str(movie_id),),
        ).fetchone()
        connection.execute(
            """
            UPDATE movies
            SET average_rating = ?, rating_count = ?, total_views = ?
            WHERE movie_id = ?
            """,
            (
                float(rating_row["average_rating"]),
                int(rating_row["rating_count"]),
                int(view_row["total_views"]),
                str(movie_id),
            ),
        )
        connection.commit()


def get_user_watch_history(user_id: str) -> pd.DataFrame:
    return _read_query(
        """
        SELECT
            w.watch_id,
            m.title,
            m.genre,
            m.year,
            w.watched_at
        FROM watch_history w
        LEFT JOIN movies m ON w.movie_id = m.movie_id
        WHERE w.user_id = ?
        ORDER BY w.watched_at DESC
        """,
        (str(user_id),),
    )


def get_user_rating_logs(user_id: str) -> pd.DataFrame:
    return _read_query(
        """
        SELECT
            r.rating_id,
            m.title,
            m.genre,
            r.rating,
            r.rated_at
        FROM ratings r
        LEFT JOIN movies m ON r.movie_id = m.movie_id
        WHERE r.user_id = ?
        ORDER BY r.rated_at DESC
        """,
        (str(user_id),),
    )


def get_genre_options() -> list[str]:
    movies = get_movies()
    if movies.empty:
        return []

    genres: set[str] = set()
    for value in movies["genre"].fillna("").astype(str):
        for genre in value.split(","):
            cleaned = genre.strip()
            if cleaned:
                genres.add(cleaned)
    return sorted(genres)


def get_next_id(prefix: str, table_name: str, id_column: str) -> str:
    initialize_database()
    start_position = len(prefix) + 1
    query = f"SELECT MAX(CAST(SUBSTR({id_column}, {start_position}) AS INTEGER)) AS max_id FROM {table_name}"
    with get_connection() as connection:
        row = connection.execute(query).fetchone()
        max_id = row["max_id"] if row and row["max_id"] is not None else 0
    return f"{prefix}{int(max_id) + 1:03d}"


def get_database_path() -> Path:
    initialize_database()
    return DB_FILE


initialize_database()
