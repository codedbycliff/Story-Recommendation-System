import numpy as np
import pandas as pd


class FeatureEngineering:

    def __init__(self, engine):

        self.engine = engine


    # =========================================================
    # RESOLVE DATABASE USER ID
    # =========================================================

    def resolve_database_user_id(self, user_id):

        query = """
        SELECT
            user_id
        FROM users
        WHERE
            CAST(user_id AS CHAR) = %(user_id)s
            OR username = %(user_id)s
        LIMIT 1
        """

        result = pd.read_sql(
            query,
            self.engine,
            params={
                "user_id": str(user_id)
            }
        )

        if result.empty:

            return user_id

        return result.iloc[0]["user_id"]


    # =========================================================
    # LOAD STORIES
    # =========================================================

    def load_stories(self):

        query = """
        SELECT
            s.story_id,
            s.title,
            s.author,
            s.category_id,
            c.category_name,
            s.language,
            s.word_count,
            s.average_rating,
            s.rating_count,
            s.like_count,
            s.read_count,
            s.completion_count,
            s.created_at,
            s.text_file
        FROM stories s
        JOIN categories c
            ON s.category_id = c.category_id
        """

        stories_df = pd.read_sql(
            query,
            self.engine
        )

        return stories_df


    # =========================================================
    # LOAD READING HISTORY
    # =========================================================

    def load_history(self, user_id):

        query = """
        SELECT
            history_id,
            user_id,
            story_id,
            read_at
        FROM reading_history
        WHERE user_id = %(user_id)s
        """

        return pd.read_sql(
            query,
            self.engine,
            params={
                "user_id": user_id
            }
        )


    # =========================================================
    # LOAD RATINGS
    # =========================================================

    def load_ratings(self, user_id):

        # -----------------------------------------------------
        # Resolve application user ID to database user ID
        #
        # Example:
        #
        # user001
        #    ↓
        # users table
        #    ↓
        # 1
        # -----------------------------------------------------

        database_user_id = (
            self.resolve_database_user_id(
                user_id
            )
        )

        query = """
        SELECT
            rating_id,
            user_id,
            story_id,
            rating
        FROM ratings
        WHERE user_id = %(user_id)s
        """

        return pd.read_sql(
            query,
            self.engine,
            params={
                "user_id": database_user_id
            }
        )


    # =========================================================
    # LOAD LIKES
    # =========================================================

    def load_likes(self, user_id):

        # -----------------------------------------------------
        # Resolve application user ID to database user ID
        # -----------------------------------------------------

        database_user_id = (
            self.resolve_database_user_id(
                user_id
            )
        )

        query = """
        SELECT
            user_id,
            story_id
        FROM likes
        WHERE user_id = %(user_id)s
        """

        return pd.read_sql(
            query,
            self.engine,
            params={
                "user_id": database_user_id
            }
        )


    # =========================================================
    # LOAD READING PROGRESS
    # =========================================================

    def load_reading_progress(self, user_id):

        query = """
        SELECT
            user_id,
            story_id,
            progress_percent,
            completed,
            started_at,
            last_read_at,
            completed_at
        FROM reading_progress
        WHERE user_id = %(user_id)s
        """

        return pd.read_sql(
            query,
            self.engine,
            params={
                "user_id": user_id
            }
        )


    # =========================================================
    # BUILD FEATURES
    # =========================================================

    def build_features(
        self,
        user_id,
        sbert_similarity=None,
        exclude_read=True
    ):

        # -----------------------------------------------------
        # Load data
        # -----------------------------------------------------

        stories_df = self.load_stories()

        history_df = self.load_history(
            user_id
        )

        ratings_df = self.load_ratings(
            user_id
        )

        likes_df = self.load_likes(
            user_id
        )

        progress_df = self.load_reading_progress(
            user_id
        )


        # -----------------------------------------------------
        # Remove already-read stories
        #
        # Normal recommendation:
        #     exclude_read = True
        #
        # LTR training:
        #     exclude_read = False
        # -----------------------------------------------------

        if exclude_read:

            read_story_ids = set(
                history_df[
                    "story_id"
                ].tolist()
            )

            feature_df = stories_df[
                ~stories_df[
                    "story_id"
                ].isin(
                    read_story_ids
                )
            ].copy()

        else:

            feature_df = stories_df.copy()


        # -----------------------------------------------------
        # If no stories remain
        # -----------------------------------------------------

        if len(feature_df) == 0:

            return feature_df


        # =====================================================
        # SBERT SIMILARITY
        # =====================================================

        if sbert_similarity is None:

            feature_df[
                "sbert_similarity"
            ] = 0.0

        else:

            feature_df[
                "sbert_similarity"
            ] = feature_df[
                "story_id"
            ].map(
                sbert_similarity
            ).fillna(0.0)


        # =====================================================
        # USER-STORY RATING
        # =====================================================

        rating_map = {}

        if len(ratings_df) > 0:

            rating_map = dict(
                zip(
                    ratings_df[
                        "story_id"
                    ],
                    ratings_df[
                        "rating"
                    ]
                )
            )

        feature_df[
            "user_story_rating"
        ] = feature_df[
            "story_id"
        ].map(
            rating_map
        ).fillna(0.0)


        # =====================================================
        # USER-STORY LIKES
        # =====================================================

        liked_story_ids = set(
            likes_df[
                "story_id"
            ].tolist()
        )

        feature_df[
            "user_story_likes"
        ] = feature_df[
            "story_id"
        ].apply(
            lambda story_id:
                1
                if story_id in liked_story_ids
                else 0
        )


        # =====================================================
        # USER GENRE PREFERENCE
        # =====================================================

        if len(ratings_df) > 0:

            rating_genres = ratings_df.merge(
                stories_df[
                    [
                        "story_id",
                        "category_name"
                    ]
                ],
                on="story_id",
                how="left"
            )

            genre_avg = (
                rating_genres
                .groupby(
                    "category_name"
                )[
                    "rating"
                ]
                .mean()
            )

            feature_df[
                "user_genre_avg_rating"
            ] = feature_df[
                "category_name"
            ].map(
                genre_avg
            ).fillna(0.0)

        else:

            feature_df[
                "user_genre_avg_rating"
            ] = 0.0


        feature_df[
            "genre_preference"
        ] = (
            feature_df[
                "user_genre_avg_rating"
            ]
            / 5.0
        )


        # =====================================================
        # USER AUTHOR PREFERENCE
        # =====================================================

        if len(ratings_df) > 0:

            rating_authors = ratings_df.merge(
                stories_df[
                    [
                        "story_id",
                        "author"
                    ]
                ],
                on="story_id",
                how="left"
            )

            author_avg = (
                rating_authors
                .groupby(
                    "author"
                )[
                    "rating"
                ]
                .mean()
            )

            feature_df[
                "user_author_avg_rating"
            ] = feature_df[
                "author"
            ].map(
                author_avg
            ).fillna(0.0)

        else:

            feature_df[
                "user_author_avg_rating"
            ] = 0.0


        feature_df[
            "author_preference"
        ] = (
            feature_df[
                "user_author_avg_rating"
            ]
            / 5.0
        )


        # =====================================================
        # SAME GENRE
        # =====================================================

        feature_df[
            "same_genre"
        ] = (
            feature_df[
                "genre_preference"
            ] > 0
        ).astype(int)


        # =====================================================
        # SAME AUTHOR
        # =====================================================

        feature_df[
            "same_author"
        ] = (
            feature_df[
                "author_preference"
            ] > 0
        ).astype(int)


        # =====================================================
        # STORY POPULARITY
        # =====================================================

        for column in [

            "average_rating",
            "rating_count",
            "like_count",
            "read_count",
            "completion_count"

        ]:

            if column not in feature_df.columns:

                feature_df[
                    column
                ] = 0


            feature_df[
                column
            ] = pd.to_numeric(
                feature_df[
                    column
                ],
                errors="coerce"
            ).fillna(0)


        # =====================================================
        # LOG POPULARITY FEATURES
        # =====================================================

        feature_df[
            "rating_count_log"
        ] = np.log1p(
            feature_df[
                "rating_count"
            ]
        )


        feature_df[
            "like_count_log"
        ] = np.log1p(
            feature_df[
                "like_count"
            ]
        )


        feature_df[
            "read_count_log"
        ] = np.log1p(
            feature_df[
                "read_count"
            ]
        )


        # =====================================================
        # USER COMPLETION RATE
        # =====================================================

        # Completion rate is calculated from the
        # user's actual reading progress.
        #
        # Example:
        #
        # 5 stories started
        # 3 stories completed
        #
        # completion_rate = 3 / 5 = 0.60
        #
        # This is a user-level behavioral feature.

        if len(progress_df) > 0:

            stories_started = len(
                progress_df
            )

            stories_completed = int(
                progress_df[
                    "completed"
                ]
                .fillna(False)
                .astype(bool)
                .sum()
            )

            if stories_started > 0:

                user_completion_rate = (
                    stories_completed
                    /
                    stories_started
                )

            else:

                user_completion_rate = 0.0

        else:

            user_completion_rate = 0.0


        # Apply the user's completion rate
        # to every candidate story.

        feature_df[
            "completion_rate"
        ] = user_completion_rate


        # =====================================================
        # ALREADY READ
        # =====================================================

        feature_df[
            "already_read"
        ] = 0


        # =====================================================
        # CLEAN NUMERIC FEATURES
        # =====================================================

        numeric_columns = [

            "sbert_similarity",

            "same_genre",
            "genre_preference",
            "user_genre_avg_rating",

            "same_author",
            "author_preference",
            "user_author_avg_rating",

            "average_rating",
            "rating_count",
            "rating_count_log",

            "like_count",
            "like_count_log",

            "read_count",
            "read_count_log",

            "completion_rate",

            "user_story_rating",
            "user_story_likes"

        ]


        for column in numeric_columns:

            feature_df[
                column
            ] = pd.to_numeric(
                feature_df[
                    column
                ],
                errors="coerce"
            ).fillna(0)


        return feature_df