from __future__ import annotations

import pandas as pd


def most_popular_genre(movies: pd.DataFrame, watch_history: pd.DataFrame) -> str:
    if movies.empty or watch_history.empty:
        return "No genre data yet"

    merged = watch_history.merge(movies[["movie_id", "genre"]], on="movie_id", how="left")
    if merged.empty:
        return "No genre data yet"

    exploded = merged.assign(genre=merged["genre"].fillna("").str.split(",")).explode("genre")
    exploded["genre"] = exploded["genre"].astype(str).str.strip()
    exploded = exploded[exploded["genre"] != ""]
    if exploded.empty:
        return "No genre data yet"

    return str(exploded["genre"].value_counts().idxmax())


def top_trending_movies(movies: pd.DataFrame, limit: int = 3) -> pd.DataFrame:
    if movies.empty:
        return pd.DataFrame(columns=["title", "genre", "average_rating", "total_views", "trending_score"])

    trending = movies.copy()
    trending["average_rating"] = pd.to_numeric(trending["average_rating"], errors="coerce").fillna(0.0)
    trending["total_views"] = pd.to_numeric(trending["total_views"], errors="coerce").fillna(0)
    trending["trending_score"] = (trending["average_rating"] * 0.6) + (trending["total_views"] * 0.4)
    trending = trending.sort_values(
        by=["trending_score", "average_rating", "total_views"],
        ascending=[False, False, False],
    )
    return trending.head(limit).reset_index(drop=True)


def watch_count_per_user(watch_history: pd.DataFrame, users: pd.DataFrame) -> pd.DataFrame:
    if watch_history.empty:
        return pd.DataFrame(columns=["user_id", "name", "watch_count"])

    counts = (
        watch_history.groupby("user_id")
        .size()
        .reset_index(name="watch_count")
        .sort_values(by=["watch_count", "user_id"], ascending=[False, True])
    )
    if users.empty:
        return counts
    return counts.merge(users[["user_id", "name"]], on="user_id", how="left")[["user_id", "name", "watch_count"]]


def top_rated_movies(movies: pd.DataFrame, limit: int = 5) -> pd.DataFrame:
    if movies.empty:
        return pd.DataFrame(columns=["title", "average_rating"])
    ranked = movies.copy()
    ranked["average_rating"] = pd.to_numeric(ranked["average_rating"], errors="coerce").fillna(0.0)
    ranked = ranked.sort_values(by=["average_rating", "rating_count"], ascending=[False, False])
    return ranked[["title", "average_rating"]].head(limit).reset_index(drop=True)


def most_watched_movies(movies: pd.DataFrame, limit: int = 5) -> pd.DataFrame:
    if movies.empty:
        return pd.DataFrame(columns=["title", "total_views"])
    watched = movies.copy()
    watched["total_views"] = pd.to_numeric(watched["total_views"], errors="coerce").fillna(0)
    watched = watched.sort_values(by=["total_views", "average_rating"], ascending=[False, False])
    return watched[["title", "genre", "total_views"]].head(limit).reset_index(drop=True)


def genre_distribution(movies: pd.DataFrame, watch_history: pd.DataFrame) -> pd.DataFrame:
    if movies.empty or watch_history.empty:
        return pd.DataFrame(columns=["genre", "watch_count"])

    merged = watch_history.merge(movies[["movie_id", "genre"]], on="movie_id", how="left")
    exploded = merged.assign(genre=merged["genre"].fillna("").str.split(",")).explode("genre")
    exploded["genre"] = exploded["genre"].astype(str).str.strip()
    exploded = exploded[exploded["genre"] != ""]
    if exploded.empty:
        return pd.DataFrame(columns=["genre", "watch_count"])

    return (
        exploded.groupby("genre")
        .size()
        .reset_index(name="watch_count")
        .sort_values(by=["watch_count", "genre"], ascending=[False, True])
    )
