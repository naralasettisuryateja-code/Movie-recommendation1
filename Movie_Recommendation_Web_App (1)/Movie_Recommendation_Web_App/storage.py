"""Local JSON/CSV storage for the Movie Recommendation web app."""
from __future__ import annotations
import csv, json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MOVIES_JSON = DATA_DIR / "movies.json"
WATCHLIST_JSON = DATA_DIR / "watchlist.json"


def ensure_data_files() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    if not MOVIES_JSON.exists():
        MOVIES_JSON.write_text("[]", encoding="utf-8")
    if not WATCHLIST_JSON.exists():
        WATCHLIST_JSON.write_text("[]", encoding="utf-8")


def load_movies() -> list[dict[str, Any]]:
    ensure_data_files()
    try:
        data = json.loads(MOVIES_JSON.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Movie data must be a JSON list")
        return data
    except (json.JSONDecodeError, OSError, ValueError):
        # Keep the original file as a backup before recovering from malformed JSON.
        if MOVIES_JSON.exists():
            backup = MOVIES_JSON.with_suffix(".corrupt.json")
            MOVIES_JSON.replace(backup)
        MOVIES_JSON.write_text("[]", encoding="utf-8")
        return []


def save_movies(movies: list[dict[str, Any]]) -> None:
    ensure_data_files()
    temp = MOVIES_JSON.with_suffix(".tmp")
    temp.write_text(json.dumps(movies, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(MOVIES_JSON)


def load_watchlist() -> list[int]:
    ensure_data_files()
    try:
        return [int(x) for x in json.loads(WATCHLIST_JSON.read_text(encoding="utf-8"))]
    except (json.JSONDecodeError, OSError, TypeError, ValueError):
        return []


def save_watchlist(ids: list[int]) -> None:
    ensure_data_files()
    WATCHLIST_JSON.write_text(json.dumps(sorted(set(ids)), indent=2), encoding="utf-8")


def export_csv(movies: list[dict[str, Any]], destination: Path) -> None:
    destination.parent.mkdir(exist_ok=True)
    fields = ["id", "title", "genres", "year", "rating", "overview"]
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for movie in movies:
            row = movie.copy()
            row["genres"] = ", ".join(row.get("genres", []))
            writer.writerow({key: row.get(key, "") for key in fields})


def import_csv(file_obj) -> tuple[list[dict[str, Any]], list[str]]:
    """Parse CSV rows; return valid records and human-readable row errors."""
    valid, errors = [], []
    try:
        reader = csv.DictReader((line.decode("utf-8") for line in file_obj))
        required = {"title", "genres", "year", "rating"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            return [], ["CSV must contain columns: title, genres, year, rating (overview is optional)."]
        for line_no, row in enumerate(reader, start=2):
            try:
                title = (row.get("title") or "").strip()
                genres = [g.strip() for g in (row.get("genres") or "").replace(";", ",").split(",") if g.strip()]
                year, rating = int(row["year"]), float(row["rating"])
                if not title: raise ValueError("title cannot be blank")
                if not genres: raise ValueError("at least one genre is required")
                if not 1888 <= year <= 2100: raise ValueError("year must be between 1888 and 2100")
                if not 0 <= rating <= 10: raise ValueError("rating must be between 0 and 10")
                valid.append({"title": title, "genres": genres, "year": year, "rating": rating,
                              "overview": (row.get("overview") or "").strip()})
            except (ValueError, TypeError, KeyError) as exc:
                errors.append(f"Row {line_no}: {exc}")
    except (UnicodeDecodeError, csv.Error) as exc:
        errors.append(f"Could not read CSV: {exc}")
    return valid, errors
