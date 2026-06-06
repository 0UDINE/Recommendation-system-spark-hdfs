import streamlit as st
import pandas as pd

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Movie Recommendation System",
    layout="wide"
)

# -----------------------------
# LOAD DATA
# -----------------------------
@st.cache_data
def load_data():
    return pd.read_parquet("/workspace/output/recommendations")

df = load_data()

# -----------------------------
# SIDEBAR
# -----------------------------
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Top Movies",
        "User Recommendations"
    ]
)

# -----------------------------
# TOP MOVIES PAGE
# -----------------------------
if page == "Top Movies":

    st.title("Top Movies")

    # Average predicted rating per movie
    top_movies = (
        df.groupby(["MovieID", "Title", "Genres"])
        .agg(
            AvgPredictedRating=("PredictedRating", "mean"),
            RecommendationCount=("UserID", "count")
        )
        .reset_index()
    )

    # Sort by rating
    top_movies = top_movies.sort_values(
        by="AvgPredictedRating",
        ascending=False
    )

    # Filters
    col1, col2 = st.columns(2)

    with col1:
        top_n = st.slider(
            "Number of movies",
            min_value=5,
            max_value=50,
            value=10
        )

    with col2:
        min_recommendations = st.slider(
            "Minimum recommendation count",
            min_value=1,
            max_value=100,
            value=10
        )

    filtered_movies = top_movies[
        top_movies["RecommendationCount"] >= min_recommendations
    ].head(top_n)

    st.subheader("Highest Rated Recommended Movies")

    st.dataframe(
        filtered_movies[
            [
                "Title",
                "Genres",
                "AvgPredictedRating",
                "RecommendationCount"
            ]
        ],
        use_container_width=True
    )

    # Bar chart
    st.subheader("Top Movie Scores")

    chart_data = filtered_movies.set_index("Title")[
        "AvgPredictedRating"
    ]

    st.bar_chart(chart_data)

# -----------------------------
# USER RECOMMENDATIONS PAGE
# -----------------------------
elif page == "User Recommendations":

    st.title("Personalized Recommendations")

    user_ids = sorted(df["UserID"].unique())

    selected_user = st.selectbox(
        "Choose a user",
        user_ids
    )

    user_recs = df[df["UserID"] == selected_user]

    user_recs = user_recs.sort_values(
        "PredictedRating",
        ascending=False
    )

    st.subheader(
        f"Top recommendations for User {selected_user}"
    )

    st.dataframe(
        user_recs[
            [
                "Title",
                "Genres",
                "PredictedRating"
            ]
        ],
        use_container_width=True
    )

    # User recommendation chart
    st.subheader("Recommendation Scores")

    chart_df = user_recs.head(10).set_index("Title")[
        "PredictedRating"
    ]

    st.bar_chart(chart_df)