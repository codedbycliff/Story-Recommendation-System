from database import get_engine
from feature_engineering import FeatureEngineering


# ============================================================
# CREATE DATABASE CONNECTION
# ============================================================

engine = get_engine()


# ============================================================
# CREATE FEATURE ENGINE
# ============================================================

feature_engineer = FeatureEngineering(
    engine
)


# ============================================================
# TEST USER
# ============================================================

USER_ID = "user001"


# ============================================================
# BUILD FEATURES
# ============================================================

feature_df = (
    feature_engineer.build_features(
        USER_ID
    )
)


# ============================================================
# DISPLAY RESULTS
# ============================================================

print("====================================")
print("FEATURE ENGINEERING TEST")
print("====================================")

print(
    "User:",
    USER_ID
)

print(
    "Candidate stories:",
    len(feature_df)
)

print(
    "Columns:",
    len(feature_df.columns)
)

print("====================================")


display_columns = [
    "story_id",
    "title",
    "category_name",
    "sbert_similarity",
    "genre_preference",
    "author_preference",
    "average_rating",
    "rating_count",
    "like_count",
    "read_count",
    "completion_rate",
    "user_story_rating",
    "user_story_likes"
]


print(
    feature_df[
        display_columns
    ].head(10)
)