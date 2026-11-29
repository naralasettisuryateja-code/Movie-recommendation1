# Movie Recommendation by Genre — Python Web Application

A local browser-based movie recommendation project built with **Python and Streamlit**. The interface is created in Python; you do not need to write HTML, CSS, or JavaScript.

## Features
- Recommend movies using one or more selected genres and a minimum rating.
- Explainable ranking score: `(10 × matching genres) + movie rating`.
- Find similar movies with TF-IDF and cosine similarity (Jaccard genre similarity is used as a fallback).
- Search and filter the movie library.
- Add, edit, and delete movies with input validation.
- Maintain a personal watchlist.
- Store data locally in JSON so it remains after restarting the app.
- Import CSV files with row-by-row validation and duplicate checks.
- View analytics charts and download CSV/Markdown reports.
- Includes 40 sample movies on first launch.

## Windows setup (VS Code / PowerShell)
1. Extract the ZIP file.
2. In VS Code, choose **File → Open Folder** and open `Movie_Recommendation_Web_App`.
3. Open a new terminal in that folder.
4. Run these commands one at a time:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, run this once in the same terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

The browser should open automatically at `http://localhost:8501`. If it does not, copy that address into Chrome or Edge.

## Project structure

```text
Movie_Recommendation_Web_App/
├── app.py                 # Streamlit web interface and page workflows
├── recommender.py         # Genre matching and similar-movie algorithms
├── storage.py             # JSON persistence and CSV import/export helpers
├── analytics.py           # Summary metrics
├── requirements.txt       # Python package dependencies
├── data/
│   ├── movies.json        # Created and updated automatically
│   └── watchlist.json     # Created and updated automatically
└── exports/               # Reserved for optional future exports
```

## Recommendation logic
- Genre recommendation: each matching genre contributes 10 points; the movie's rating is added to that score. Results are sorted from highest score to lowest.
- Similar movies: TF-IDF converts genres and descriptions into numeric text vectors; cosine similarity compares those vectors. If scikit-learn is unavailable, the app falls back to Jaccard similarity on genre sets.

## CSV import format
Required columns: `title,genres,year,rating`. Optional column: `overview`.

Example:

```csv
title,genres,year,rating,overview
Example Film,"Action, Sci-Fi",2024,8.1,A science fiction adventure
```

## Notes
- This project runs locally; it does not require an external movie API or internet access after dependencies are installed.
- The project brief originally describes a terminal interface and lists a GUI as an optional enhancement. This version adapts the same core requirements into a Streamlit browser interface as requested.
