"""Movie Recommendation by Genre - browser UI powered entirely by Python + Streamlit."""
from __future__ import annotations
import io
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from analytics import summarize
from recommender import recommend_by_genres, similar_movies
from storage import load_movies, save_movies, load_watchlist, save_watchlist, import_csv, export_csv

st.set_page_config(page_title="Movie Recommendation by Genre", page_icon="🎬", layout="wide")

GENRES = ["Action", "Adventure", "Animation", "Comedy", "Crime", "Drama", "Family", "Fantasy",
          "Horror", "Mystery", "Romance", "Sci-Fi", "Thriller", "Documentary", "Musical", "War"]
DATA_PATH = Path(__file__).resolve().parent / "data" / "movies.json"


def seed_data() -> list[dict]:
    rows = [
        ("The Shawshank Redemption", ["Drama", "Crime"], 1994, 9.3, "Two imprisoned men bond over years, finding hope and friendship."),
        ("The Dark Knight", ["Action", "Crime", "Drama"], 2008, 9.0, "Batman faces a criminal mastermind who creates chaos in Gotham."),
        ("Inception", ["Action", "Sci-Fi", "Thriller"], 2010, 8.8, "A skilled thief enters dreams to steal and plant ideas."),
        ("Interstellar", ["Adventure", "Drama", "Sci-Fi"], 2014, 8.7, "Explorers travel through a wormhole to find a future for humanity."),
        ("The Matrix", ["Action", "Sci-Fi"], 1999, 8.7, "A hacker discovers that reality is a computer simulation."),
        ("Pulp Fiction", ["Crime", "Drama"], 1994, 8.9, "Interconnected stories unfold in the criminal underworld of Los Angeles."),
        ("Forrest Gump", ["Drama", "Romance"], 1994, 8.8, "A kind-hearted man witnesses major moments in American history."),
        ("The Lion King", ["Animation", "Adventure", "Family"], 1994, 8.5, "A young lion prince learns responsibility and courage."),
        ("Spirited Away", ["Animation", "Fantasy", "Adventure"], 2001, 8.6, "A girl enters a mysterious spirit world and seeks a way home."),
        ("Coco", ["Animation", "Family", "Musical"], 2017, 8.4, "A boy explores the Land of the Dead to understand his family."),
        ("Toy Story", ["Animation", "Adventure", "Comedy", "Family"], 1995, 8.3, "Toys come alive when humans are not around."),
        ("Finding Nemo", ["Animation", "Adventure", "Comedy", "Family"], 2003, 8.2, "A clownfish crosses the ocean to find his missing son."),
        ("The Grand Budapest Hotel", ["Adventure", "Comedy", "Drama"], 2014, 8.1, "A hotel concierge and lobby boy become involved in a mystery."),
        ("Parasite", ["Thriller", "Drama", "Comedy"], 2019, 8.5, "Two families become connected through deception and class conflict."),
        ("Get Out", ["Horror", "Mystery", "Thriller"], 2017, 7.8, "A visit to a partner's family reveals disturbing secrets."),
        ("A Quiet Place", ["Drama", "Horror", "Sci-Fi"], 2018, 7.5, "A family survives in silence while creatures hunt by sound."),
        ("Knives Out", ["Comedy", "Crime", "Mystery"], 2019, 7.9, "A detective investigates the death of a wealthy novelist."),
        ("La La Land", ["Comedy", "Drama", "Musical", "Romance"], 2016, 8.0, "A musician and actor pursue their dreams in Los Angeles."),
        ("Titanic", ["Drama", "Romance"], 1997, 7.9, "A romance unfolds aboard a famous ill-fated ocean liner."),
        ("Mad Max: Fury Road", ["Action", "Adventure", "Sci-Fi"], 2015, 8.1, "Survivors race across a desert wasteland in a high-speed escape."),
        ("Gladiator", ["Action", "Adventure", "Drama"], 2000, 8.5, "A betrayed Roman general seeks justice in the arena."),
        ("The Avengers", ["Action", "Adventure", "Sci-Fi"], 2012, 8.0, "Superheroes unite to protect Earth from an alien invasion."),
        ("Jurassic Park", ["Adventure", "Sci-Fi", "Thriller"], 1993, 8.2, "A theme park of cloned dinosaurs becomes dangerous."),
        ("Home Alone", ["Comedy", "Family"], 1990, 7.7, "A child defends his home after being left behind at Christmas."),
        ("Inside Out", ["Animation", "Comedy", "Drama", "Family"], 2015, 8.1, "Emotions guide a young girl through a major life change."),
        ("Up", ["Animation", "Adventure", "Comedy", "Family"], 2009, 8.3, "An elderly man and a young scout take a balloon-powered journey."),
        ("The Conjuring", ["Horror", "Mystery", "Thriller"], 2013, 7.5, "Paranormal investigators help a family in a haunted farmhouse."),
        ("Shutter Island", ["Mystery", "Thriller", "Drama"], 2010, 8.2, "A marshal investigates a disappearance at a remote institution."),
        ("The Prestige", ["Drama", "Mystery", "Thriller"], 2006, 8.5, "Two rival magicians become obsessed with surpassing each other."),
        ("Whiplash", ["Drama", "Musical"], 2014, 8.5, "A young drummer faces an intense and demanding instructor."),
        ("The Social Network", ["Drama"], 2010, 7.8, "The founding of a major social networking company brings conflict."),
        ("Dangal", ["Action", "Drama", "Family"], 2016, 8.3, "A former wrestler trains his daughters to compete in wrestling."),
        ("3 Idiots", ["Comedy", "Drama", "Romance"], 2009, 8.4, "Three engineering students challenge pressure and expectations."),
        ("Baahubali: The Beginning", ["Action", "Adventure", "Drama"], 2015, 8.0, "A young man discovers his royal heritage and a hidden kingdom."),
        ("RRR", ["Action", "Drama"], 2022, 7.8, "Two revolutionaries form a powerful friendship during colonial rule."),
        ("Drishyam", ["Crime", "Drama", "Thriller"], 2013, 8.2, "A father uses careful planning to protect his family."),
        ("Kantara", ["Action", "Drama", "Thriller"], 2022, 8.2, "A village conflict connects tradition, land, and a local guardian."),
        ("Zindagi Na Milegi Dobara", ["Adventure", "Comedy", "Drama", "Romance"], 2011, 8.2, "Three friends take a road trip that changes their outlook."),
        ("Taare Zameen Par", ["Drama", "Family"], 2007, 8.3, "A teacher helps a child discover his strengths and creativity."),
        ("The Martian", ["Adventure", "Drama", "Sci-Fi"], 2015, 8.0, "An astronaut uses science and ingenuity to survive on Mars."),
    ]
    return [{"id": i + 1, "title": title, "genres": genres, "year": year, "rating": rating, "overview": overview}
            for i, (title, genres, year, rating, overview) in enumerate(rows)]


def get_movies() -> list[dict]:
    movies = load_movies()
    if not movies:
        movies = seed_data()
        save_movies(movies)
    return movies


def next_id(movies: list[dict]) -> int:
    return max((int(m.get("id", 0)) for m in movies), default=0) + 1


def validate_movie(title: str, genres: list[str], year: int, rating: float) -> str | None:
    if not title.strip(): return "Movie title cannot be blank."
    if not genres: return "Choose at least one genre."
    if not 1888 <= year <= 2100: return "Year must be between 1888 and 2100."
    if not 0 <= rating <= 10: return "Rating must be between 0 and 10."
    return None


movies = get_movies()
watchlist = load_watchlist()

with st.sidebar:
    st.title("🎬 Movie Hub")
    page = st.radio("Navigate", ["Dashboard", "Recommendations", "Movie Library", "Manage Movies", "Watchlist", "Analytics & Reports", "Import CSV"], label_visibility="collapsed")
    st.divider()
    st.caption("Python + Streamlit · Local JSON storage")

st.title("🎬 Movie Recommendation by Genre")
st.caption("Discover movies by your favourite genres, explore similar titles, and manage your personal movie collection.")

if page == "Dashboard":
    summary = summarize(movies)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Movies in library", summary["total_movies"])
    c2.metric("Average rating", f"{summary['average_rating']}/10")
    c3.metric("Genres", len(summary["genre_counts"]))
    c4.metric("Watchlist", len(watchlist))
    st.subheader("Popular picks")
    top = sorted(movies, key=lambda m: float(m.get("rating", 0)), reverse=True)[:5]
    cols = st.columns(5)
    for col, movie in zip(cols, top):
        with col:
            st.markdown(f"**{movie['title']}**")
            st.caption(f"{movie['year']} · ⭐ {movie['rating']}/10")
            st.write(" · ".join(movie["genres"]))
    st.info("Choose **Recommendations** in the sidebar to get suggestions based on genres you enjoy.")

elif page == "Recommendations":
    st.subheader("Find movies you'll enjoy")
    selected = st.multiselect("Select one or more genres", GENRES, default=["Action"])
    min_rating = st.slider("Minimum IMDb-style rating", 0.0, 10.0, 7.0, 0.5)
    limit = st.slider("Number of recommendations", 1, 20, 10)
    results = recommend_by_genres(movies, selected, min_rating, limit) if selected else []
    st.caption("Ranking formula: (10 × matching genres) + movie rating. This is a transparent genre-matching score, not a prediction of personal taste.")
    if results:
        st.success(f"Found {len(results)} recommendation(s).")
        for movie in results:
            with st.container(border=True):
                left, right = st.columns([5, 1])
                with left:
                    st.markdown(f"**{movie['title']}** ({movie['year']}) · ⭐ {movie['rating']}/10")
                    st.caption("Genres: " + ", ".join(movie["genres"]))
                    st.write(movie.get("overview", "No description available."))
                with right:
                    st.metric("Match score", movie["recommendation_score"])
                    if st.button("Similar movies", key=f"sim_{movie['id']}"):
                        st.session_state["similar_for"] = int(movie["id"])
        if st.session_state.get("similar_for"):
            target_id = st.session_state["similar_for"]
            target = next((m for m in movies if int(m["id"]) == target_id), None)
            if target:
                st.subheader(f"Similar to {target['title']}")
                for item in similar_movies(movies, target_id, 5):
                    st.write(f"- **{item['title']}** · similarity {item['similarity']:.2f} · {', '.join(item['genres'])}")
    elif selected:
        st.warning("No movies match those filters. Try a lower minimum rating or different genres.")
    else:
        st.info("Select at least one genre to see recommendations.")

elif page == "Movie Library":
    st.subheader("Browse the movie collection")
    q = st.text_input("Search by title, genre, or description")
    genre_filter = st.selectbox("Filter by genre", ["All genres"] + GENRES)
    filtered = []
    for m in movies:
        text = (m["title"] + " " + " ".join(m["genres"]) + " " + m.get("overview", "")).casefold()
        if q.casefold() in text and (genre_filter == "All genres" or genre_filter in m["genres"]):
            filtered.append(m)
    st.caption(f"Showing {len(filtered)} of {len(movies)} movies")
    if filtered:
        df = pd.DataFrame([{"Title": m["title"], "Year": m["year"], "Rating": m["rating"], "Genres": ", ".join(m["genres"]), "Overview": m.get("overview", "")} for m in filtered])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.warning("No movies found for this search.")

elif page == "Manage Movies":
    st.subheader("Add a movie")
    with st.form("add_movie_form", clear_on_submit=True):
        title = st.text_input("Movie title")
        genres = st.multiselect("Genres", GENRES)
        a, b = st.columns(2)
        year = a.number_input("Release year", min_value=1888, max_value=2100, value=2024, step=1)
        rating = b.number_input("Rating (0–10)", min_value=0.0, max_value=10.0, value=7.0, step=0.1)
        overview = st.text_area("Short description")
        submitted = st.form_submit_button("Add movie", type="primary")
        if submitted:
            error = validate_movie(title, genres, int(year), float(rating))
            if error: st.error(error)
            elif any(m["title"].casefold() == title.strip().casefold() for m in movies): st.error("That movie is already in the library.")
            else:
                movies.append({"id": next_id(movies), "title": title.strip(), "genres": genres, "year": int(year), "rating": float(rating), "overview": overview.strip()})
                save_movies(movies); st.success("Movie added and saved to local JSON storage."); st.rerun()
    st.divider()
    st.subheader("Edit or delete a movie")
    if movies:
        labels = {f"{m['title']} ({m['year']}) · ID {m['id']}": m for m in movies}
        chosen_label = st.selectbox("Choose movie", list(labels))
        chosen = labels[chosen_label]
        with st.form("edit_movie_form"):
            new_title = st.text_input("Title", value=chosen["title"])
            new_genres = st.multiselect("Genres", GENRES, default=[g for g in chosen["genres"] if g in GENRES])
            x, y = st.columns(2)
            new_year = x.number_input("Year", 1888, 2100, int(chosen["year"]))
            new_rating = y.number_input("Rating", 0.0, 10.0, float(chosen["rating"]), step=0.1)
            new_overview = st.text_area("Description", value=chosen.get("overview", ""))
            save_edit = st.form_submit_button("Save changes")
            if save_edit:
                error = validate_movie(new_title, new_genres, int(new_year), float(new_rating))
                if error: st.error(error)
                else:
                    for m in movies:
                        if int(m["id"]) == int(chosen["id"]):
                            m.update(title=new_title.strip(), genres=new_genres, year=int(new_year), rating=float(new_rating), overview=new_overview.strip())
                    save_movies(movies); st.success("Changes saved."); st.rerun()
        if st.button("Delete selected movie", type="secondary"):
            movies = [m for m in movies if int(m["id"]) != int(chosen["id"])]
            save_movies(movies); save_watchlist([i for i in watchlist if i != int(chosen["id"])])
            st.success("Movie deleted."); st.rerun()
    else:
        st.info("No movies in the library yet. Add one above.")

elif page == "Watchlist":
    st.subheader("Your watchlist")
    options = {f"{m['title']} ({m['year']})": int(m["id"]) for m in movies}
    if options:
        selected_title = st.selectbox("Add a movie to your watchlist", ["Choose a movie"] + list(options))
        if selected_title != "Choose a movie" and st.button("Add to watchlist"):
            movie_id = options[selected_title]
            if movie_id not in watchlist:
                watchlist.append(movie_id); save_watchlist(watchlist); st.success("Added to watchlist."); st.rerun()
            else: st.info("This movie is already in your watchlist.")
    watch_movies = [m for m in movies if int(m["id"]) in watchlist]
    if watch_movies:
        for m in watch_movies:
            c1, c2 = st.columns([5, 1])
            c1.write(f"**{m['title']}** ({m['year']}) · ⭐ {m['rating']}/10")
            if c2.button("Remove", key=f"remove_{m['id']}"):
                watchlist.remove(int(m["id"])); save_watchlist(watchlist); st.rerun()
    else:
        st.info("Your watchlist is empty. Add a movie above.")

elif page == "Analytics & Reports":
    st.subheader("Library analytics")
    summary = summarize(movies)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total movies", summary["total_movies"])
    c2.metric("Average rating", f"{summary['average_rating']}/10")
    c3.metric("Release-year span", f"{summary['year_range'][0]}–{summary['year_range'][1]}" if movies else "—")
    if movies:
        counts = summary["genre_counts"]
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.bar(list(counts.keys()), list(counts.values()))
        ax.set_title("Movies by genre"); ax.set_ylabel("Number of movies"); ax.tick_params(axis="x", rotation=35)
        fig.tight_layout(); st.pyplot(fig); plt.close(fig)
        fig2, ax2 = plt.subplots(figsize=(8, 3.5))
        ax2.hist([float(m["rating"]) for m in movies], bins=10, edgecolor="black")
        ax2.set_title("Movie rating distribution"); ax2.set_xlabel("Rating"); ax2.set_ylabel("Number of movies")
        fig2.tight_layout(); st.pyplot(fig2); plt.close(fig2)
        top = summary["highest_rated"]
        st.write(f"**Highest-rated movie:** {top['title']} ({top['rating']}/10)")
    csv_buffer = io.StringIO()
    import csv as csv_module
    writer = csv_module.DictWriter(csv_buffer, fieldnames=["id", "title", "genres", "year", "rating", "overview"])
    writer.writeheader()
    for m in movies:
        writer.writerow({"id": m["id"], "title": m["title"], "genres": ", ".join(m["genres"]), "year": m["year"], "rating": m["rating"], "overview": m.get("overview", "")})
    st.download_button("⬇ Download movie catalogue (CSV)", csv_buffer.getvalue(), "movie_catalogue.csv", "text/csv")
    report = ["# Movie Library - Executive Summary", "", f"- Total movies: {summary['total_movies']}", f"- Average rating: {summary['average_rating']}/10", f"- Release year range: {summary['year_range'][0]}–{summary['year_range'][1]}", "", "## Genre counts"]
    report += [f"- {genre}: {count}" for genre, count in summary["genre_counts"].most_common()]
    st.download_button("⬇ Download executive summary (Markdown)", "\n".join(report), "executive_summary.md", "text/markdown")

elif page == "Import CSV":
    st.subheader("Bulk import movies")
    st.write("Upload a CSV with columns **title, genres, year, rating** and optional **overview**. Separate multiple genres with commas.")
    upload = st.file_uploader("Choose CSV file", type=["csv"])
    if upload and st.button("Validate and import CSV", type="primary"):
        valid, errors = import_csv(upload)
        existing_titles = {m["title"].casefold() for m in movies}
        added = 0
        for row in valid:
            if row["title"].casefold() in existing_titles:
                errors.append(f"Skipped duplicate title: {row['title']}"); continue
            row["id"] = next_id(movies); movies.append(row); existing_titles.add(row["title"].casefold()); added += 1
        if added: save_movies(movies)
        st.success(f"Imported {added} valid movie(s).")
        if errors:
            st.warning(f"{len(errors)} row issue(s) found:")
            for error in errors: st.write(f"- {error}")

st.divider()
st.caption("Movie Recommendation by Genre · Academic project · Data is stored locally in data/movies.json and data/watchlist.json")