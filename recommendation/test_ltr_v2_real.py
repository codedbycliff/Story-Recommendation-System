import joblib
import numpy as np

from recommendation.database import get_engine
from recommendation.feature_engineering import FeatureEngineering


# ============================================================
# CONFIGURATION
# ============================================================

USER_ID = "user001"

MODEL_PATH = (
    "models/lightgbm_ltr_model_v2.pkl"
)

FEATURE_CONFIG_PATH = (
    "models/ltr_feature_config_v2.pkl"
)


# ============================================================
# INITIALIZE
# ============================================================

print("====================================")
print("REAL USER LTR V2 TEST")
print("====================================")

engine = get_engine()

feature_engineering = FeatureEngineering(
    engine
)


# ============================================================
# LOAD MODEL
# ============================================================

print()
print("Loading LightGBM V2...")

model = joblib.load(
    MODEL_PATH
)

features = joblib.load(
    FEATURE_CONFIG_PATH
)["features"]

print(
    "Model loaded:",
    type(model).__name__
)

print(
    "Features:",
    len(features)
)


# ============================================================
# BUILD REAL USER FEATURES
# ============================================================

print()
print("Building features for:")
print(
    USER_ID
)

feature_df = (
    feature_engineering
    .build_features(
        user_id=USER_ID,

        # Important:
        # This is the normal recommendation mode.
        exclude_read=True
    )
)


print(
    "Candidate stories:",
    len(feature_df)
)


# ============================================================
# VALIDATE FEATURES
# ============================================================

missing = [

    feature

    for feature in features

    if feature not in feature_df.columns

]


if missing:

    raise ValueError(
        f"Missing features: {missing}"
    )


X = feature_df[
    features
].astype(float)


print(
    "Feature matrix:",
    X.shape
)


# ============================================================
# PREDICT
# ============================================================

print()
print("Generating V2 scores...")

scores = model.predict(
    X
)


feature_df[
    "v2_score"
] = scores


# ============================================================
# STATISTICS
# ============================================================

print()
print("====================================")
print("V2 SCORE STATISTICS")
print("====================================")

print(
    "Minimum:",
    float(
        np.min(scores)
    )
)

print(
    "Maximum:",
    float(
        np.max(scores)
    )
)

print(
    "Unique scores:",
    len(
        np.unique(scores)
    )
)


# ============================================================
# TOP 10
# ============================================================

print()
print("====================================")
print("TOP 10 FOR user001")
print("====================================")


top10 = (
    feature_df
    .sort_values(
        "v2_score",
        ascending=False
    )
    .head(10)
)


print(
    top10[
        [
            "story_id",
            "title",
            "author",
            "category_name",
            "sbert_similarity",
            "same_genre",
            "genre_preference",
            "user_genre_avg_rating",
            "average_rating",
            "user_story_rating",
            "user_story_likes",
            "completion_rate",
            "v2_score"
        ]
    ].to_string(
        index=False
    )
)


print()
print("====================================")
print("REAL USER V2 TEST COMPLETE")
print("====================================")