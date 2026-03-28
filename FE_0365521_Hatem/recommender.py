from __future__ import annotations

from typing import List

import pandas as pd


def get_user_watched_movie_ids(user_id: str, watch_history: pd.DataFrame) -> List[str]:
    if watch_history.empty:
        return []
    watched = watch_history[watch_history["user_id"].astype(str) == str(user_id)]
    return watched["movie_id"].astype(str).tolist()


def get_user_liked_genres(user_id: str, ratings: pd.DataFrame, movies: pd.DataFrame) -> list[str]:
    if ratings.empty or movies.empty:
        return []

    user_ratings = ratings[ratings["user_id"].astype(str) == str(user_id)].copy()
    if user_ratings.empty:
        return []

    user_ratings["rating"] = pd.to_numeric(user_ratings["rating"], errors="coerce").fillna(0.0)
    liked = user_ratings[user_ratings["rating"] >= 4.0]
    if liked.empty:
        return []

    merged = liked.merge(movies[["movie_id", "genre"]], on="movie_id", how="left")
    if merged.empty:
        return []

    genres: list[str] = []
    for value in merged["genre"].fillna("").astype(str):
        for genre in value.split(","):
            cleaned = genre.strip()
            if cleaned:
                genres.append(cleaned)
    return genres


def recommend_top_n(
    user_id: str,
    preferred_genres: list[str],
    movies: pd.DataFrame,
    watch_history: pd.DataFrame,
    ratings: pd.DataFrame | None = None,
    limit: int = 5,
) -> pd.DataFrame:
    if movies.empty:
        return pd.DataFrame(
            columns=[
                "movie_id",
                "title",
                "genre",
                "year",
                "average_rating",
                "total_views",
                "recommendation_score",
            ]
        )

    watched_movie_ids = set(get_user_watched_movie_ids(user_id, watch_history))
    preferred = {genre.strip().lower() for genre in preferred_genres if genre.strip()}
    liked = {
        genre.strip().lower()
        for genre in get_user_liked_genres(user_id, ratings if ratings is not None else pd.DataFrame(), movies)
        if genre.strip()
    }
    all_preferences = preferred.union(liked)

    scored = movies.copy()
    scored["genre_match_score"] = scored["genre"].fillna("").apply(
        lambda value: len(all_preferences.intersection({genre.strip().lower() for genre in str(value).split(",")}))
    )
    scored["average_rating"] = pd.to_numeric(scored["average_rating"], errors="coerce").fillna(0.0)
    scored["total_views"] = pd.to_numeric(scored["total_views"], errors="coerce").fillna(0)
    scored["popularity_bonus"] = (scored["total_views"] / 10).clip(upper=2)
    scored["recommendation_score"] = (
        (scored["genre_match_score"] * 3) + scored["average_rating"] + scored["popularity_bonus"]
    )
    scored = scored[~scored["movie_id"].astype(str).isin(watched_movie_ids)]
    scored = scored.sort_values(
        by=["recommendation_score", "average_rating", "total_views", "title"],
        ascending=[False, False, False, True],
    )
    return scored.head(limit).reset_index(drop=True)


def search_movies(
    movies: pd.DataFrame,
    title_keyword: str = "",
    genre: str = "",
    year: str = "",
) -> pd.DataFrame:
    if movies.empty:
        return movies

    results = movies.copy()

    if title_keyword.strip():
        results = results[results["title"].str.contains(title_keyword.strip(), case=False, na=False)]

    if genre.strip():
        results = results[results["genre"].str.contains(genre.strip(), case=False, na=False)]

    if year.strip():
        results = results[results["year"].astype(str) == year.strip()]

    return results.reset_index(drop=True)
