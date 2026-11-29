"""Genre-based recommendation logic with an optional TF-IDF similarity engine."""
from __future__ import annotations


def recommend_by_genres(movies: list[dict], selected_genres: list[str], min_rating: float = 0.0,
                        limit: int = 10) -> list[dict]:
    selected = {g.casefold() for g in selected_genres}
    results = []
    for movie in movies:
        movie_genres = {g.casefold() for g in movie.get("genres", [])}
        matches = len(selected & movie_genres)
        rating = float(movie.get("rating", 0))
        if matches and rating >= min_rating:
            item = movie.copy()
            item["match_count"] = matches
            item["recommendation_score"] = round(matches * 10 + rating, 2)
            results.append(item)
    return sorted(results, key=lambda x: (x["recommendation_score"], x["rating"]), reverse=True)[:limit]


def similar_movies(movies: list[dict], movie_id: int, limit: int = 5) -> list[dict]:
    target = next((m for m in movies if int(m["id"]) == int(movie_id)), None)
    if not target:
        return []
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        documents = [" ".join(m.get("genres", [])) + " " + m.get("overview", "") for m in movies]
        matrix = TfidfVectorizer(stop_words="english").fit_transform(documents)
        index = next(i for i, m in enumerate(movies) if int(m["id"]) == int(movie_id))
        scores = cosine_similarity(matrix[index], matrix).flatten()
        ranked = sorted(enumerate(scores), key=lambda pair: pair[1], reverse=True)
        return [{**movies[i], "similarity": round(float(score), 3)} for i, score in ranked
                if i != index][:limit]
    except (ImportError, ValueError, StopIteration):
        target_genres = set(target.get("genres", []))
        scored = []
        for movie in movies:
            if int(movie["id"]) == int(movie_id):
                continue
            genres = set(movie.get("genres", []))
            union = target_genres | genres
            score = len(target_genres & genres) / len(union) if union else 0
            scored.append((score, movie))
        return [{**m, "similarity": round(score, 3)} for score, m in
                sorted(scored, key=lambda pair: pair[0], reverse=True)[:limit]]
