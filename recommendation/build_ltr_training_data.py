import joblib
import numpy as np
import pandas as pd

from sqlalchemy import text

from recommendation.database import get_engine
from recommendation.feature_engineering import FeatureEngineering


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_FEATURES = joblib.load(
    "models/ltr_feature_config.pkl"
)["features"]


# ============================================================
# DATABASE
# ============================================================

engine = get_engine()

feature_engineering = FeatureEngineering(
    engine
)


print("====================================")
print("BUILDING LTR TRAINING DATA")
print("====================================")


# ============================================================
# LOAD USERS
# ============================================================

with engine.connect() as connection:

    users_df = pd.read_sql(
        text("""
            SELECT
                user_id,
                username
            FROM users
        """),
        connection
    )


print()
print(
    "Users:",
    len(users_df)
)


# ============================================================
# LOAD RATINGS
# ============================================================

with engine.connect() as connection:

    ratings_df = pd.read_sql(
        text("""
            SELECT
                user_id,
                story_id,
                rating
            FROM ratings
        """),
        connection
    )


print(
    "Ratings:",
    len(ratings_df)
)


# ============================================================
# LOAD LIKES
# ============================================================

with engine.connect() as connection:

    likes_df = pd.read_sql(
        text("""
            SELECT
                user_id,
                story_id
            FROM likes
        """),
        connection
    )


print(
    "Likes:",
    len(likes_df)
)


# ============================================================
# LOAD READING HISTORY
# ============================================================

with engine.connect() as connection:

    history_df = pd.read_sql(
        text("""
            SELECT
                user_id,
                story_id
            FROM reading_history
        """),
        connection
    )


print(
    "Reading history:",
    len(history_df)
)


# ============================================================
# LOAD READING PROGRESS
# ============================================================

with engine.connect() as connection:

    progress_df = pd.read_sql(
        text("""
            SELECT
                user_id,
                story_id,
                progress_percent,
                completed
            FROM reading_progress
        """),
        connection
    )


print(
    "Reading progress:",
    len(progress_df)
)


# ============================================================
# USER LIST
# ============================================================

user_ids = users_df[
    "user_id"
].astype(str).unique().tolist()


print()
print(
    "Unique users:",
    len(user_ids)
)


# ============================================================
# BUILD USER LTR DATA
# ============================================================

all_ltr_rows = []

groups = []


for user_id in user_ids:

    print()
    print("------------------------------------")
    print(
        "Processing user:",
        user_id
    )


    # --------------------------------------------------------
    # BUILD FEATURES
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
            "No candidate stories."
        )

        continue


    # --------------------------------------------------------
    # CHECK FEATURES
    # --------------------------------------------------------

    missing_features = [

        feature

        for feature in MODEL_FEATURES

        if feature not in feature_df.columns

    ]


    if missing_features:

        raise ValueError(
            f"Missing features for {user_id}: "
            f"{missing_features}"
        )


    # --------------------------------------------------------
    # KEEP MODEL FEATURES
    # --------------------------------------------------------

    user_ltr_df = feature_df[
        MODEL_FEATURES
        + [
            "story_id",
            "title",
            "author",
            "category_name"
        ]
    ].copy()


    user_ltr_df[
        "user_id"
    ] = user_id


    # --------------------------------------------------------
    # INITIAL RELEVANCE
    # --------------------------------------------------------

    user_ltr_df[
        "relevance"
    ] = 0


    # ========================================================
    # RATING SIGNAL
    # ========================================================

    user_ratings = ratings_df[
        ratings_df[
            "user_id"
        ].astype(str) == str(user_id)
    ]


    rating_map = dict(
        zip(
            user_ratings[
                "story_id"
            ],
            user_ratings[
                "rating"
            ]
        )
    )


    for index, row in user_ltr_df.iterrows():

        story_id = row[
            "story_id"
        ]


        if story_id in rating_map:

            rating = float(
                rating_map[
                    story_id
                ]
            )


            if rating >= 4.0:

                user_ltr_df.at[
                    index,
                    "relevance"
                ] = max(
                    user_ltr_df.at[
                        index,
                        "relevance"
                    ],
                    3
                )

            elif rating >= 3.0:

                user_ltr_df.at[
                    index,
                    "relevance"
                ] = max(
                    user_ltr_df.at[
                        index,
                        "relevance"
                    ],
                    2
                )


    # ========================================================
    # LIKE SIGNAL
    # ========================================================

    user_likes = likes_df[
        likes_df[
            "user_id"
        ].astype(str) == str(user_id)
    ]


    liked_story_ids = set(
        user_likes[
            "story_id"
        ].tolist()
    )


    user_ltr_df.loc[
        user_ltr_df[
            "story_id"
        ].isin(
            liked_story_ids
        ),
        "relevance"
    ] = np.maximum(
        user_ltr_df.loc[
            user_ltr_df[
                "story_id"
            ].isin(
                liked_story_ids
            ),
            "relevance"
        ],
        2
    )


    # ========================================================
    # COMPLETION SIGNAL
    # ========================================================

    user_progress = progress_df[
        progress_df[
            "user_id"
        ].astype(str) == str(user_id)
    ]


    completed_story_ids = set(
        user_progress[
            user_progress[
                "completed"
            ].fillna(False).astype(bool)
        ][
            "story_id"
        ].tolist()
    )


    user_ltr_df.loc[
        user_ltr_df[
            "story_id"
        ].isin(
            completed_story_ids
        ),
        "relevance"
    ] = 3


    # ========================================================
    # PARTIAL READING SIGNAL
    # ========================================================

    partial_progress = user_progress[
        user_progress[
            "progress_percent"
        ] >= 50
    ]


    partial_story_ids = set(
        partial_progress[
            "story_id"
        ].tolist()
    )


    user_ltr_df.loc[
        user_ltr_df[
            "story_id"
        ].isin(
            partial_story_ids
        ),
        "relevance"
    ] = np.maximum(
        user_ltr_df.loc[
            user_ltr_df[
                "story_id"
            ].isin(
                partial_story_ids
            ),
            "relevance"
        ],
        1
    )


    # ========================================================
    # APPEND USER DATA
    # ========================================================

    all_ltr_rows.append(
        user_ltr_df
    )


    groups.append(
        len(user_ltr_df)
    )


    print(
        "Candidate stories:",
        len(user_ltr_df)
    )


    print(
        "Positive interactions:",
        int(
            (
                user_ltr_df[
                    "relevance"
                ] > 0
            ).sum()
        )
    )


# ============================================================
# COMBINE ALL USERS
# ============================================================

if not all_ltr_rows:

    raise RuntimeError(
        "No LTR training rows were generated."
    )


ltr_df = pd.concat(
    all_ltr_rows,
    ignore_index=True
)


# ============================================================
# FEATURE MATRIX
# ============================================================

X = ltr_df[
    MODEL_FEATURES
].astype(float)


y = ltr_df[
    "relevance"
].astype(int)


# ============================================================
# VALIDATION
# ============================================================

print()
print("====================================")
print("FINAL LTR TRAINING DATA")
print("====================================")

print(
    "Users:",
    ltr_df[
        "user_id"
    ].nunique()
)

print(
    "Rows:",
    len(ltr_df)
)

print(
    "Features:",
    X.shape[1]
)

print(
    "Positive interactions:",
    int(
        (y > 0).sum()
    )
)

print(
    "Zero interactions:",
    int(
        (y == 0).sum()
    )
)

print(
    "Maximum relevance:",
    int(
        y.max()
    )
)

print(
    "Groups:",
    groups
)


print()
print(
    "Feature columns:"
)

print(
    MODEL_FEATURES
)


# ============================================================
# SAVE TRAINING DATA
# ============================================================

ltr_df.to_pickle(
    "models/ltr_training_data.pkl"
)

joblib.dump(
    MODEL_FEATURES,
    "models/ltr_training_features.pkl"
)


print()
print("Training data saved:")
print(
    "models/ltr_training_data.pkl"
)

print(
    "models/ltr_training_features.pkl"
)


print()
print("====================================")
print("LTR DATA BUILD COMPLETE")
print("====================================")