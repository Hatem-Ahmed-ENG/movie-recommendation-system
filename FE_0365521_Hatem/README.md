# Movie Recommendation System

A Streamlit movie recommendation system with user login, movie search, ratings, recommendations, and an admin console.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Default access

- Admin key: `ADMIN2026`
- Sample user IDs: `U001`, `U002`, `U003`
- Sample password: `pass123`

## Project structure

- `app.py`: Streamlit interface
- `models.py`: Core domain classes
- `data_manager.py`: SQLite persistence helpers and seed loading
- `recommender.py`: Recommendation logic
- `analytics.py`: Insights and engagement metrics
- `auth.py`: Registration and login helpers
- `utils.py`: Shared formatting helpers
- `data/`: SQLite database and seed files
