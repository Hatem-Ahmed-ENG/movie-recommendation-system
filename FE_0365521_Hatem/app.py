from __future__ import annotations

import pandas as pd
import streamlit as st

from analytics import (
    genre_distribution,
    most_popular_genre,
    most_watched_movies,
    top_rated_movies,
    top_trending_movies,
    watch_count_per_user,
)
from auth import login_admin, login_user, register_user
from data_manager import (
    add_rating_record,
    add_watch_record,
    delete_movie,
    get_genre_options,
    get_movie_by_id,
    get_movies,
    get_next_id,
    get_ratings,
    get_user_rating_logs,
    get_user_watch_history,
    get_users,
    get_watch_history,
    recalculate_movie_metrics,
    upsert_movie,
)
from recommender import recommend_top_n, search_movies
from ui_theme import apply_theme, render_page_intro, render_top_nav, themed_bar_chart
from utils import now_string


st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)


def initialize_session() -> None:
    defaults = {
        "role": None,
        "user": None,
        "admin_authorized": False,
        "page": "Dashboard",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def logout() -> None:
    st.session_state["role"] = None
    st.session_state["user"] = None
    st.session_state["admin_authorized"] = False
    st.session_state["page"] = "Dashboard"
    st.rerun()


def load_data() -> dict[str, pd.DataFrame]:
    return {
        "movies": get_movies(),
        "users": get_users(),
        "ratings": get_ratings(),
        "watch_history": get_watch_history(),
    }


def render_landing() -> None:
    render_top_nav()

    left, right = st.columns([1.2, 1])
    with left:
        st.markdown(
            """
            <div class="hero-shell">
                <div class="hero-kicker">AI-Powered Movie Discovery</div>
                <h1 class="hero-title">A Cleaner Movie Recommendation System With Real Data Storage</h1>
                <p class="hero-copy">
                    This application combines movie search, ratings, personalized recommendations,
                    watch history, trending insights, and a protected admin console in one place.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        feature1, feature2, feature3 = st.columns(3)
        with feature1:
            st.markdown(
                """
                <div class="mini-note">
                    <h4>Recommendations</h4>
                    <p>Genre matching, average ratings, and watch signals are combined into one score.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with feature2:
            st.markdown(
                """
                <div class="mini-note">
                    <h4>Analytics</h4>
                    <p>Trending movies, popular genres, watch counts, and user activity logs.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with feature3:
            st.markdown(
                """
                <div class="mini-note">
                    <h4>Database</h4>
                    <p>SQLite is used to store movies, users, ratings, and watch history.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right:
        st.markdown(
            """
            <div class="visual-shell">
                <div class="visual-orbit">
                    <div class="orb one"></div>
                    <div class="orb two"></div>
                    <div class="orb three"></div>
                    <div class="orb four"></div>
                    <div class="visual-center">🎬</div>
                </div>
                <div class="pill-grid">
                    <div class="pill">User Login</div>
                    <div class="pill">Admin Login</div>
                    <div class="pill">Trending Insights</div>
                    <div class="pill">Movie Database</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.subheader("Access Portal")
        st.caption("Use the sample accounts below or register a new account.")
        info1, info2, info3 = st.columns(3)
        with info1:
            st.info("Sample users: `U001`, `U002`, `U003`")
        with info2:
            st.info("Sample password: `pass123`")
        with info3:
            st.info("Admin key: `ADMIN2026`")

        tab_register, tab_login, tab_admin = st.tabs(["Register", "User Login", "Admin Login"])

        with tab_register:
            with st.form("register_form"):
                user_id = st.text_input("User ID")
                name = st.text_input("Full Name")
                password = st.text_input("Password", type="password")
                preferred_genres = st.multiselect("Preferred Genres", options=get_genre_options())
                submitted = st.form_submit_button("Create Account")

            if submitted:
                success, message = register_user(user_id, name, password, preferred_genres)
                if success:
                    st.success(message)
                else:
                    st.error(message)

        with tab_login:
            with st.form("login_form"):
                user_id = st.text_input("User ID", key="login_user_id")
                password = st.text_input("Password", type="password", key="login_password")
                submitted = st.form_submit_button("Login as User")

            if submitted:
                user = login_user(user_id, password)
                if user:
                    st.session_state["role"] = "user"
                    st.session_state["user"] = user
                    st.session_state["page"] = "Dashboard"
                    st.rerun()
                st.error("Invalid user ID or password.")

        with tab_admin:
            with st.form("admin_form"):
                admin_key = st.text_input("Admin Key", type="password")
                submitted = st.form_submit_button("Login as Admin")

            if submitted:
                if login_admin(admin_key):
                    st.session_state["role"] = "admin"
                    st.session_state["admin_authorized"] = True
                    st.session_state["page"] = "Admin Console"
                    st.rerun()
                st.error("Invalid admin key.")


def render_quick_actions(role: str) -> None:
    if role == "user":
        with st.container(border=True):
            st.caption("Quick Menu")
            if st.button("Dashboard", use_container_width=True, key="quick_dashboard"):
                st.session_state["page"] = "Dashboard"
                st.rerun()
            if st.button("Search and Rate", use_container_width=True, key="quick_search"):
                st.session_state["page"] = "Search and Rate"
                st.rerun()
            if st.button("Recommendations", use_container_width=True, key="quick_recommendations"):
                st.session_state["page"] = "Recommendations"
                st.rerun()
            if st.button("Logout", use_container_width=True, key="quick_logout_user", type="primary"):
                logout()
    else:
        with st.container(border=True):
            st.caption("Quick Menu")
            if st.button("Admin Console", use_container_width=True, key="quick_admin_console"):
                st.session_state["page"] = "Admin Console"
                st.rerun()
            if st.button("Logout", use_container_width=True, key="quick_logout_admin", type="primary"):
                logout()


def render_user_dashboard(data: dict[str, pd.DataFrame]) -> None:
    user = st.session_state["user"]
    nav_col, content_col = st.columns([0.24, 0.76], gap="large")
    with nav_col:
        render_quick_actions("user")
    with content_col:
        render_page_intro(
            f"User Dashboard: {user['name']}",
            f"User ID: {user['user_id']} | Review recommendations, watch history, ratings, and visual insights.",
        )

    recommendations = recommend_top_n(
        user_id=user["user_id"],
        preferred_genres=user["preferred_genres"],
        movies=data["movies"],
        watch_history=data["watch_history"],
        ratings=data["ratings"],
        limit=5,
    )
    popular_genre_value = most_popular_genre(data["movies"], data["watch_history"])
    trending = top_trending_movies(data["movies"], limit=3)
    user_history = get_user_watch_history(user["user_id"])
    user_ratings = get_user_rating_logs(user["user_id"])

    metric1, metric2, metric3 = st.columns(3)
    with metric1:
        st.metric("Movies Watched", len(user_history))
    with metric2:
        st.metric("Ratings Submitted", len(user_ratings))
    with metric3:
        st.metric("Most Popular Genre", popular_genre_value)

    left, right = st.columns([1.2, 1])
    with left:
        with st.container(border=True):
            st.subheader("Top Recommended Movies")
            if recommendations.empty:
                st.info("No recommendations yet. Add more watch and rating activity first.")
            else:
                st.dataframe(
                    recommendations[
                        ["title", "genre", "year", "average_rating", "total_views", "recommendation_score"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
    with right:
        with st.container(border=True):
            st.subheader("Top 3 Trending Movies")
            st.dataframe(
                trending[["title", "genre", "average_rating", "total_views", "trending_score"]],
                use_container_width=True,
                hide_index=True,
            )

    history_col, ratings_col = st.columns(2)
    with history_col:
        with st.container(border=True):
            st.subheader("Watch History")
            st.dataframe(user_history, use_container_width=True, hide_index=True)
    with ratings_col:
        with st.container(border=True):
            st.subheader("Rating Logs")
            st.dataframe(user_ratings, use_container_width=True, hide_index=True)

    chart_left, chart_right = st.columns(2)
    with chart_left:
        with st.container(border=True):
            st.subheader("Top Rated Movies")
            rated = top_rated_movies(data["movies"], limit=5)
            if not rated.empty:
                fig = themed_bar_chart(rated, x="title", y="average_rating", text_auto=".2f")
                fig.update_layout(xaxis_title="Movie", yaxis_title="Average Rating")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No rating data available.")
    with chart_right:
        with st.container(border=True):
            st.subheader("Genre Popularity")
            genre_df = genre_distribution(data["movies"], data["watch_history"])
            if not genre_df.empty:
                fig = themed_bar_chart(genre_df, x="genre", y="watch_count", text_auto=True)
                fig.update_layout(xaxis_title="Genre", yaxis_title="Watch Count")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No genre data available.")


def render_search_and_rate(data: dict[str, pd.DataFrame]) -> None:
    user = st.session_state["user"]
    nav_col, content_col = st.columns([0.24, 0.76], gap="large")
    with nav_col:
        render_quick_actions("user")
    with content_col:
        render_page_intro(
            "Search, Watch, and Rate Movies",
            "Search the catalog by title, genre, or year, then record watch and rating actions to update analytics and recommendations.",
        )

    movies = data["movies"]
    filter1, filter2, filter3 = st.columns(3)
    with filter1:
        title_keyword = st.text_input("Search by title keyword")
    with filter2:
        genre_filter = st.selectbox("Search by genre", options=[""] + get_genre_options())
    with filter3:
        years = sorted(movies["year"].dropna().astype(int).astype(str).unique().tolist()) if not movies.empty else []
        year_filter = st.selectbox("Search by year", options=[""] + years)

    results = search_movies(movies, title_keyword=title_keyword, genre=genre_filter, year=year_filter)

    left, right = st.columns([1.2, 1])
    with left:
        with st.container(border=True):
            st.subheader("Search Results")
            if results.empty:
                st.warning("No movies matched your search filters.")
            else:
                st.dataframe(
                    results[["movie_id", "title", "genre", "year", "average_rating", "total_views"]],
                    use_container_width=True,
                    hide_index=True,
                )
    with right:
        with st.container(border=True):
            st.subheader("Movie Activity")
            if results.empty:
                st.info("Pick filters that return at least one movie.")
            else:
                movie_options = {
                    f"{row.movie_id} - {row.title} ({row.year})": row.movie_id
                    for row in results.itertuples(index=False)
                }
                selected_label = st.selectbox("Select a movie", options=list(movie_options.keys()))
                selected_movie_id = movie_options[selected_label]
                selected_movie = get_movie_by_id(selected_movie_id)
                st.write(f"**Title:** {selected_movie['title']}")
                st.write(f"**Genre:** {selected_movie['genre']}")
                st.write(f"**Year:** {selected_movie['year']}")
                st.write(f"**Average Rating:** {selected_movie['average_rating']}")
                st.write(f"**Description:** {selected_movie['description']}")

                rating_value = st.slider("Rate this movie", min_value=1.0, max_value=5.0, value=4.0, step=0.5)
                action = st.radio("Choose action", options=["Watch Movie", "Rate Movie", "Watch and Rate"])
                if st.button("Submit Activity"):
                    if action in {"Watch Movie", "Watch and Rate"}:
                        add_watch_record(
                            {
                                "watch_id": get_next_id("W", "watch_history", "watch_id"),
                                "user_id": user["user_id"],
                                "movie_id": selected_movie_id,
                                "watched_at": now_string(),
                            }
                        )
                    if action in {"Rate Movie", "Watch and Rate"}:
                        add_rating_record(
                            {
                                "rating_id": get_next_id("R", "ratings", "rating_id"),
                                "user_id": user["user_id"],
                                "movie_id": selected_movie_id,
                                "rating": rating_value,
                                "rated_at": now_string(),
                            }
                        )
                    recalculate_movie_metrics(selected_movie_id)
                    st.success("Activity recorded. Recommendations and analytics are updated.")
                    st.rerun()

    with st.container(border=True):
        st.subheader("Updated Recommendations")
        top_n = st.slider("Number of updated recommendations", min_value=3, max_value=10, value=5, step=1)
        refreshed_movies = get_movies()
        refreshed_history = get_watch_history()
        refreshed_ratings = get_ratings()
        updated = recommend_top_n(
            user_id=user["user_id"],
            preferred_genres=user["preferred_genres"],
            movies=refreshed_movies,
            watch_history=refreshed_history,
            ratings=refreshed_ratings,
            limit=top_n,
        )
        st.dataframe(
            updated[["title", "genre", "year", "average_rating", "recommendation_score"]],
            use_container_width=True,
            hide_index=True,
        )


def render_recommendations(data: dict[str, pd.DataFrame]) -> None:
    user = st.session_state["user"]
    nav_col, content_col = st.columns([0.24, 0.76], gap="large")
    with nav_col:
        render_quick_actions("user")
    with content_col:
        render_page_intro(
            "Recommendation Insights",
            "View personalized movie recommendations and ranking results here.",
        )

    top_n = st.slider("Select Top-N recommendations", min_value=3, max_value=10, value=10, step=1)
    recommendations = recommend_top_n(
        user_id=user["user_id"],
        preferred_genres=user["preferred_genres"],
        movies=data["movies"],
        watch_history=data["watch_history"],
        ratings=data["ratings"],
        limit=top_n,
    )

    left, right = st.columns([1.2, 0.9])
    with left:
        with st.container(border=True):
            st.subheader("Top-N Recommendations")
            st.dataframe(
                recommendations[
                    ["title", "genre", "year", "average_rating", "total_views", "recommendation_score"]
                ],
                use_container_width=True,
                hide_index=True,
            )
    with right:
        with st.container(border=True):
            st.subheader("Recommendation Logic Used")
            st.markdown(
                "- Matching genres with the user's preferred genres and viewing pattern\n"
                "- Highest average movie ratings\n"
                "- A popularity bonus from watch counts\n"
                "- Already watched movies are excluded from the final list"
            )


def render_admin_console(data: dict[str, pd.DataFrame]) -> None:
    nav_col, content_col = st.columns([0.24, 0.76], gap="large")
    with nav_col:
        render_quick_actions("admin")
    with content_col:
        render_page_intro(
            "Admin Console",
            "Manage the movie database, monitor user engagement, and review trending content through the protected admin area.",
        )

    movies = data["movies"]
    users = data["users"]
    history = data["watch_history"]

    manage_tab, edit_tab, delete_tab, analytics_tab = st.tabs(
        ["Add Movie", "Edit Movie", "Delete Movie", "Analytics"]
    )

    with manage_tab:
        with st.container(border=True):
            with st.form("add_movie_form"):
                title = st.text_input("Movie Title")
                genre = st.text_input("Genre(s)")
                year = st.number_input("Release Year", min_value=1900, max_value=2100, value=2024, step=1)
                description = st.text_area("Description")
                submitted = st.form_submit_button("Add Movie")

            if submitted:
                upsert_movie(
                    get_next_id("M", "movies", "movie_id"),
                    {
                        "title": title.strip(),
                        "genre": genre.strip(),
                        "year": int(year),
                        "description": description.strip(),
                        "average_rating": 0.0,
                        "rating_count": 0,
                        "total_views": 0,
                    },
                )
                st.success("Movie added successfully.")
                st.rerun()

    with edit_tab:
        with st.container(border=True):
            if movies.empty:
                st.info("No movies available to edit.")
            else:
                movie_map = {f"{row.movie_id} - {row.title}": row.movie_id for row in movies.itertuples(index=False)}
                selected_label = st.selectbox("Select a movie to edit", options=list(movie_map.keys()))
                selected_movie = get_movie_by_id(movie_map[selected_label])

                with st.form("edit_movie_form"):
                    title = st.text_input("Movie Title", value=str(selected_movie["title"]))
                    genre = st.text_input("Genre(s)", value=str(selected_movie["genre"]))
                    year = st.number_input(
                        "Release Year",
                        min_value=1900,
                        max_value=2100,
                        value=int(selected_movie["year"]),
                        step=1,
                    )
                    description = st.text_area("Description", value=str(selected_movie["description"]))
                    submitted = st.form_submit_button("Save Changes")

                if submitted:
                    upsert_movie(
                        str(selected_movie["movie_id"]),
                        {
                            "title": title.strip(),
                            "genre": genre.strip(),
                            "year": int(year),
                            "description": description.strip(),
                            "average_rating": float(selected_movie["average_rating"]),
                            "rating_count": int(selected_movie["rating_count"]),
                            "total_views": int(selected_movie["total_views"]),
                        },
                    )
                    st.success("Movie updated successfully.")
                    st.rerun()

    with delete_tab:
        with st.container(border=True):
            if movies.empty:
                st.info("No movies available to delete.")
            else:
                movie_map = {f"{row.movie_id} - {row.title}": row.movie_id for row in movies.itertuples(index=False)}
                selected_label = st.selectbox("Select a movie to remove", options=list(movie_map.keys()), key="delete_select")
                selected_id = movie_map[selected_label]
                if st.button("Delete Selected Movie"):
                    delete_movie(selected_id)
                    st.success("Movie removed successfully.")
                    st.rerun()

    with analytics_tab:
        with st.container(border=True):
            st.subheader("Engagement Analytics")
            metric1, metric2, metric3 = st.columns(3)
            with metric1:
                st.metric("Most Popular Genre", most_popular_genre(movies, history))
            with metric2:
                st.metric("Total Movies", len(movies))
            with metric3:
                st.metric("Total Watch Events", len(history))

            left, right = st.columns(2)
            with left:
                st.markdown("**Most Watched Movies**")
                st.dataframe(most_watched_movies(movies, limit=5), use_container_width=True, hide_index=True)
            with right:
                st.markdown("**Top Active Users**")
                st.dataframe(watch_count_per_user(history, users).head(5), use_container_width=True, hide_index=True)

            st.markdown("**Trending Movie List**")
            trending = top_trending_movies(movies, limit=5)
            st.dataframe(
                trending[["title", "genre", "average_rating", "total_views", "trending_score"]],
                use_container_width=True,
                hide_index=True,
            )

            genre_df = genre_distribution(movies, history)
            if not genre_df.empty:
                fig = themed_bar_chart(genre_df, x="genre", y="watch_count", text_auto=True)
                fig.update_layout(xaxis_title="Genre", yaxis_title="Watch Count")
                st.plotly_chart(fig, use_container_width=True)


def render_sidebar(role: str) -> str:
    st.sidebar.title("MovieMRS")
    if role == "user":
        st.sidebar.caption(f"Logged in as: {st.session_state['user']['name']}")
        options = ["Dashboard", "Search and Rate", "Recommendations"]
        current = st.session_state.get("page", "Dashboard")
        page = st.sidebar.radio("Navigate", options, index=options.index(current) if current in options else 0)
    else:
        st.sidebar.caption("Logged in as: Admin")
        options = ["Admin Console"]
        current = st.session_state.get("page", "Admin Console")
        page = st.sidebar.radio("Navigate", options, index=options.index(current) if current in options else 0)

    st.session_state["page"] = page
    if st.sidebar.button("Logout"):
        logout()
    return page


apply_theme()
initialize_session()
data = load_data()

if st.session_state["role"] is None:
    render_landing()
elif st.session_state["role"] == "user":
    selected_page = render_sidebar("user")
    if selected_page == "Dashboard":
        render_user_dashboard(data)
    elif selected_page == "Search and Rate":
        render_search_and_rate(data)
    else:
        render_recommendations(data)
elif st.session_state["role"] == "admin" and st.session_state["admin_authorized"]:
    render_sidebar("admin")
    render_admin_console(data)
else:
    logout()
