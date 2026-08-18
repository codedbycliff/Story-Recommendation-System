import os
import numpy as np
import pandas as pd

from .database import get_engine
from .feature_engineering import FeatureEngineering


class StoryRecommender:

    def __init__(self):

        print("====================================")
        print("INITIALIZING RECOMMENDATION ENGINE")
        print("====================================")

        # =====================================================
        # DATABASE
        # =====================================================

        self.engine = get_engine()

        print("Database engine initialized.")


        # =====================================================
        # IMPORTANT:
        # LOAD LIGHTGBM BEFORE SBERT
        # =====================================================

        print()
        print("Loading LightGBM first...")

        from .ltr_engine import (
            LightGBMRecommendationRanker
        )

        self.ranker = (
            LightGBMRecommendationRanker()
        )

        print("LightGBM initialized successfully.")


        # =====================================================
        # NOW LOAD SBERT
        # =====================================================

        print()
        print("Loading SBERT second...")

        from .sbert_engine import (
            SBERTRecommendationEngine
        )

        self.sbert = (
            SBERTRecommendationEngine()
        )

        print("SBERT initialized successfully.")


        # =====================================================
        # FEATURE ENGINEERING
        # =====================================================

        self.feature_engineer = (
            FeatureEngineering(
                self.engine
            )
        )


        # =====================================================
        # STORY EMBEDDINGS
        # =====================================================

        base_dir = os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )


        embedding_path = os.path.join(
            base_dir,
            "embeddings",
            "story_embeddings.npy"
        )


        self.story_embeddings = np.load(
            embedding_path
        )


        print()
        print(
            "Story embeddings loaded:",
            self.story_embeddings.shape
        )


        print()
        print("====================================")
        print("RECOMMENDATION ENGINE READY")
        print("====================================")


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
            s.text_file
        FROM stories s
        JOIN categories c
            ON s.category_id = c.category_id
        ORDER BY s.story_id
        """

        return pd.read_sql(
            query,
            self.engine
        )


    # =========================================================
    # GET USER HISTORY
    # =========================================================

    def get_user_history(
        self,
        user_id
    ):

        query = """
        SELECT
            story_id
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
    # CREATE USER EMBEDDING
    # =========================================================

    def create_user_embedding(
        self,
        user_id,
        stories_df
    ):

        history_df = (
            self.get_user_history(
                user_id
            )
        )


        if len(history_df) == 0:

            return None


        history_story_ids = set(
            history_df[
                "story_id"
            ].tolist()
        )


        history_indices = []


        story_id_list = (
            stories_df[
                "story_id"
            ].tolist()
        )


        for story_id in history_story_ids:

            if story_id in story_id_list:

                index = story_id_list.index(
                    story_id
                )


                if index < len(
                    self.story_embeddings
                ):

                    history_indices.append(
                        index
                    )


        if len(history_indices) == 0:

            return None


        history_embeddings = (
            self.story_embeddings[
                history_indices
            ]
        )


        user_embedding = (
            self.sbert.create_user_embedding(
                history_embeddings
            )
        )


        return user_embedding


    # =========================================================
    # CALCULATE SBERT SIMILARITY
    # =========================================================

    def calculate_story_similarities(
        self,
        user_embedding,
        stories_df
    ):

        similarity_map = {}


        for index, row in stories_df.iterrows():

            story_id = row[
                "story_id"
            ]


            if index >= len(
                self.story_embeddings
            ):

                similarity_map[
                    story_id
                ] = 0.0

                continue


            story_embedding = (
                self.story_embeddings[
                    index
                ]
            )


            similarity = (
                self.sbert.calculate_similarity(
                    user_embedding,
                    story_embedding
                )
            )


            similarity_map[
                story_id
            ] = similarity


        return similarity_map


    # =========================================================
    # RECOMMEND
    # =========================================================

    def recommend(
        self,
        user_id,
        top_n=10
    ):

        print()
        print("====================================")
        print(
            "GENERATING RECOMMENDATIONS"
        )
        print(
            "User:",
            user_id
        )
        print("====================================")


        # -----------------------------------------------------
        # LOAD STORIES
        # -----------------------------------------------------

        stories_df = (
            self.load_stories()
        )


        print(
            "Total stories:",
            len(stories_df)
        )


        # -----------------------------------------------------
        # USER EMBEDDING
        # -----------------------------------------------------

        user_embedding = (
            self.create_user_embedding(
                user_id,
                stories_df
            )
        )


        if user_embedding is None:

            print(
                "User has no usable reading history."
            )

            return pd.DataFrame()


        # -----------------------------------------------------
        # SBERT SIMILARITY
        # -----------------------------------------------------

        similarity_map = (
            self.calculate_story_similarities(
                user_embedding,
                stories_df
            )
        )


        print(
            "SBERT similarities calculated."
        )


        # -----------------------------------------------------
        # FEATURE ENGINEERING
        # -----------------------------------------------------

        feature_df = (
            self.feature_engineer.build_features(
                user_id,
                similarity_map
            )
        )


        if len(feature_df) == 0:

            print(
                "No candidate stories available."
            )

            return pd.DataFrame()


        print(
            "Feature rows:",
            len(feature_df)
        )


        # -----------------------------------------------------
        # LIGHTGBM RANKING
        # -----------------------------------------------------

        ranked_df = (
            self.ranker.rank(
                feature_df
            )
        )


        # -----------------------------------------------------
        # TOP N
        # -----------------------------------------------------

        recommendations = (
            ranked_df
            .head(top_n)
            .copy()
        )


        print()
        print("====================================")
        print(
            "TOP",
            top_n,
            "RECOMMENDATIONS"
        )
        print("====================================")


        display_columns = [
            "story_id",
            "title",
            "author",
            "category_name",
            "sbert_similarity",
            "ranking_score"
        ]


        print(
            recommendations[
                display_columns
            ].to_string(
                index=False
            )
        )


        return recommendations