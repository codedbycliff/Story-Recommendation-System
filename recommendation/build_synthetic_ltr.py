import joblib
import numpy as np
import pandas as pd

from recommendation.database import get_engine
from recommendation.feature_engineering import FeatureEngineering


# ============================================================
# CONFIGURATION
# ============================================================

FEATURE_CONFIG_PATH = (
    "models/ltr_feature_config.pkl"
)

OUTPUT_PATH = (
    "models/synthetic_ltr_training_data.pkl"
)

MODEL_FEATURES = joblib.load(
    FEATURE_CONFIG_PATH
)["features"]


# ============================================================
# SYNTHETIC USER PROFILES
# ============================================================

SYNTHETIC_USERS = {

    "train_user_02": {
        "preferred_genres": [
            "mystery"
        ]
    },

    "train_user_03": {
        "preferred_genres": [
            "autobiography"
        ]
    },

    "train_user_04": {
        "preferred_genres": [
            "fantasy"
        ]
    },

    "train_user_05": {
        "preferred_genres": [
            "philosophy"
        ]
    },

    "train_user_06": {
        "preferred_genres": [
            "science fiction"
        ]
    }
}


# ============================================================
# DATABASE
# ============================================================

engine = get_engine()

feature_engineering = FeatureEngineering(
    engine
)


print("====================================")
print("BUILDING IMPROVED SYNTHETIC LTR DATA")
print("====================================")


# ============================================================
# LOAD STORIES
# ============================================================

stories_df = (
    feature_engineering
    .load_stories()
)


print(
    "Stories:",
    len(stories_df)
)


# ============================================================
# BUILD TRAINING DATA
# ============================================================

all_rows = []


for user_id, profile in SYNTHETIC_USERS.items():

    print()
    print("------------------------------------")
    print(
        "Processing:",
        user_id
    )


    # --------------------------------------------------------
    # Load all stories as candidates
    # --------------------------------------------------------

    feature_df = (
        feature_engineering
        .build_features(
            user_id=user_id,
            exclude_read=False
        )
    )


    if feature_df.empty:

        print(
            "No stories available."
        )

        continue


    feature_df = feature_df.copy()


    # ========================================================
    # NORMALIZE GENRE
    # ========================================================

    feature_df[
        "_genre_normalized"
    ] = (
        feature_df[
            "category_name"
        ]
        .astype(str)
        .str.strip()
        .str.lower()
    )


    preferred_genres = [

        genre
        .strip()
        .lower()

        for genre in
        profile[
            "preferred_genres"
        ]

    ]


    # ========================================================
    # SAME GENRE
    # ========================================================

    feature_df[
        "same_genre"
    ] = feature_df[
        "_genre_normalized"
    ].isin(
        preferred_genres
    ).astype(int)


    # ========================================================
    # USER GENRE AVERAGE RATING
    #
    # Synthetic user likes preferred genres.
    # We encode that preference using the SAME
    # feature that the real LTR model uses.
    # ========================================================

    feature_df[
        "user_genre_avg_rating"
    ] = np.where(

        feature_df[
            "same_genre"
        ] == 1,

        5.0,

        0.0

    )


    # ========================================================
    # GENRE PREFERENCE
    # ========================================================

    feature_df[
        "genre_preference"
    ] = (
        feature_df[
            "user_genre_avg_rating"
        ]
        / 5.0
    )


    # ========================================================
    # AUTHOR FEATURES
    #
    # No synthetic author preference is used.
    # ========================================================

    feature_df[
        "same_author"
    ] = 0


    feature_df[
        "author_preference"
    ] = 0.0


    feature_df[
        "user_author_avg_rating"
    ] = 0.0


    # ========================================================
    # USER-STORY FEATURES
    # ========================================================

    feature_df[
        "user_story_rating"
    ] = 0.0


    feature_df[
        "user_story_likes"
    ] = 0


    # ========================================================
    # COMPLETION RATE
    #
    # Synthetic users have no actual reading history.
    # Keep this at zero rather than inventing behavior.
    # ========================================================

    feature_df[
        "completion_rate"
    ] = 0.0


    # ========================================================
    # RELEVANCE LABEL
    # ========================================================

    feature_df[
        "relevance"
    ] = 0


    # --------------------------------------------------------
    # Preferred genre = highly relevant
    # --------------------------------------------------------

    preferred_mask = (
        feature_df[
            "same_genre"
        ] == 1
    )


    feature_df.loc[
        preferred_mask,
        "relevance"
    ] = 3


    # --------------------------------------------------------
    # High-quality stories outside preferred genre
    # --------------------------------------------------------

    high_quality_mask = (

        (
            feature_df[
                "average_rating"
            ] >= 4.0
        )

        &

        (
            feature_df[
                "same_genre"
            ] == 0
        )

    )


    feature_df.loc[
        high_quality_mask,
        "relevance"
    ] = 1


    # ========================================================
    # USER ID
    # ========================================================

    feature_df[
        "user_id"
    ] = user_id


    # ========================================================
    # CLEANUP
    # ========================================================

    feature_df = feature_df.drop(
        columns=[
            "_genre_normalized"
        ]
    )


    # ========================================================
    # VALIDATE REQUIRED FEATURES
    # ========================================================

    missing_features = [

        feature

        for feature in MODEL_FEATURES

        if feature not in feature_df.columns

    ]


    if missing_features:

        raise ValueError(
            f"Missing features for "
            f"{user_id}: "
            f"{missing_features}"
        )


    # ========================================================
    # KEEP REQUIRED COLUMNS
    # ========================================================

    keep_columns = (

        MODEL_FEATURES

        +

        [
            "user_id",
            "story_id",
            "title",
            "author",
            "category_name",
            "relevance"
        ]

    )


    feature_df = feature_df[
        keep_columns
    ]


    all_rows.append(
        feature_df
    )


    print(
        "Rows:",
        len(feature_df)
    )

    print(
        "Preferred genre rows:",
        int(
            (
                feature_df[
                    "same_genre"
                ] == 1
            ).sum()
        )
    )

    print(
        "Positive rows:",
        int(
            (
                feature_df[
                    "relevance"
                ] > 0
            ).sum()
        )
    )


# ============================================================
# COMBINE
# ============================================================

if not all_rows:

    raise RuntimeError(
        "No synthetic training data generated."
    )


synthetic_ltr_df = pd.concat(
    all_rows,
    ignore_index=True
)


# ============================================================
# VALIDATE
# ============================================================

missing_features = [

    feature

    for feature in MODEL_FEATURES

    if feature not in synthetic_ltr_df.columns

]


if missing_features:

    raise ValueError(
        f"Final dataset missing features: "
        f"{missing_features}"
    )


# ============================================================
# FINAL SUMMARY
# ============================================================

print()
print("====================================")
print("FINAL SYNTHETIC LTR DATA")
print("====================================")

print(
    "Users:",
    synthetic_ltr_df[
        "user_id"
    ].nunique()
)

print(
    "Rows:",
    len(synthetic_ltr_df)
)

print(
    "Features:",
    len(MODEL_FEATURES)
)

print(
    "Positive:",
    int(
        (
            synthetic_ltr_df[
                "relevance"
            ] > 0
        ).sum()
    )
)

print(
    "Zero:",
    int(
        (
            synthetic_ltr_df[
                "relevance"
            ] == 0
        ).sum()
    )
)

print(
    "Maximum relevance:",
    int(
        synthetic_ltr_df[
            "relevance"
        ].max()
    )
)

print()
print(
    "Groups:"
)

print(
    synthetic_ltr_df
    .groupby(
        "user_id"
    )
    .size()
    .tolist()
)


print()
print(
    "Relevance distribution:"
)

print(
    synthetic_ltr_df[
        "relevance"
    ]
    .value_counts()
    .sort_index()
)


# ============================================================
# FEATURE SAMPLE
# ============================================================

print()
print("====================================")
print("FEATURE SAMPLE")
print("====================================")

print(
    synthetic_ltr_df[
        [
            "user_id",
            "story_id",
            "category_name",
            "same_genre",
            "genre_preference",
            "user_genre_avg_rating",
            "relevance"
        ]
    ]
    .head(15)
    .to_string(
        index=False
    )
)


# ============================================================
# SAVE
# ============================================================

synthetic_ltr_df.to_pickle(
    OUTPUT_PATH
)


print()
print(
    "Saved:",
    OUTPUT_PATH
)

print()
print("====================================")
print("SYNTHETIC DATA BUILD COMPLETE")
print("====================================")