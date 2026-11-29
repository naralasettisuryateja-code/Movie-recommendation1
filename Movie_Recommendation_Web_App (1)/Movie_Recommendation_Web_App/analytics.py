"""Summary metrics and chart data helpers."""
from collections import Counter


def summarize(movies: list[dict]) -> dict:
    ratings = [float(m.get("rating", 0)) for m in movies]
    genres = Counter(g for movie in movies for g in movie.get("genres", []))
    return {
        "total_movies": len(movies),
        "average_rating": round(sum(ratings) / len(ratings), 2) if ratings else 0,
        "highest_rated": max(movies, key=lambda m: float(m.get("rating", 0)), default=None),
        "genre_counts": genres,
        "year_range": (min((int(m["year"]) for m in movies), default=0),
                       max((int(m["year"]) for m in movies), default=0)),
    }
