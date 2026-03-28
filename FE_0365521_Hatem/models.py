from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Movie:
    movie_id: str
    title: str
    genre: str
    year: int
    description: str = ""
    average_rating: float = 0.0
    rating_count: int = 0
    total_views: int = 0

    def add_rating(self, rating: float) -> None:
        total_score = self.average_rating * self.rating_count
        self.rating_count += 1
        self.average_rating = round((total_score + rating) / self.rating_count, 2)

    def register_view(self) -> None:
        self.total_views += 1

    def get_average_rating(self) -> float:
        return round(self.average_rating, 2)


@dataclass
class User:
    user_id: str
    name: str
    password: str
    preferred_genres: List[str] = field(default_factory=list)

    def watch_movie(self, movie_id: str, watch_history: List[dict]) -> None:
        watch_history.append({"user_id": self.user_id, "movie_id": movie_id})

    def rate_movie(self, movie_id: str, rating: float, ratings: List[dict]) -> None:
        ratings.append({"user_id": self.user_id, "movie_id": movie_id, "rating": rating})


@dataclass
class Admin:
    admin_key: str
    role: str = "system_admin"

    def is_authorized(self, provided_key: str) -> bool:
        return self.admin_key == provided_key


@dataclass
class RecommendationEngine:
    movies: List[Movie]
    users: List[User]

    def recommend_movies(
        self,
        user: User,
        watched_movie_ids: List[str],
        limit: int = 5,
    ) -> List[Movie]:
        preferred = {genre.strip().lower() for genre in user.preferred_genres if genre.strip()}
        ranked: List[tuple[float, Movie]] = []

        for movie in self.movies:
            if movie.movie_id in watched_movie_ids:
                continue

            genres = {genre.strip().lower() for genre in movie.genre.split(",")}
            genre_match = len(preferred.intersection(genres))
            rating_score = movie.average_rating
            popularity_bonus = min(movie.total_views / 10, 2)
            final_score = (genre_match * 3) + rating_score + popularity_bonus
            ranked.append((final_score, movie))

        ranked.sort(key=lambda item: (item[0], item[1].average_rating, item[1].total_views), reverse=True)
        return [movie for _, movie in ranked[:limit]]

    def find_popular_genre(self, watched_genres: List[str]) -> Optional[str]:
        if not watched_genres:
            return None

        counts: dict[str, int] = {}
        for genre in watched_genres:
            counts[genre] = counts.get(genre, 0) + 1

        return max(counts, key=counts.get)
