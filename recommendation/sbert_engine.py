import os
import numpy as np

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
# PROJECT ROOT
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


# ============================================================
# SBERT MODEL PATH
# ============================================================

SBERT_MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "sbert_model"
)


# ============================================================
# SBERT RECOMMENDATION ENGINE
# ============================================================

class SBERTRecommendationEngine:

    def __init__(self):

        print("Loading SBERT model...")

        self.model = SentenceTransformer(
            SBERT_MODEL_PATH
        )

        print(
            "SBERT model loaded successfully."
        )


    # ========================================================
    # CREATE EMBEDDING
    # ========================================================

    def create_embedding(self, text):

        return self.model.encode(
            text,
            normalize_embeddings=True
        )


    # ========================================================
    # CREATE USER EMBEDDING
    # ========================================================

    def create_user_embedding(
        self,
        story_embeddings
    ):

        if len(story_embeddings) == 0:

            return None


        user_embedding = np.mean(
            story_embeddings,
            axis=0
        )


        # Normalize user embedding

        norm = np.linalg.norm(
            user_embedding
        )


        if norm > 0:

            user_embedding = (
                user_embedding / norm
            )


        return user_embedding


    # ========================================================
    # COSINE SIMILARITY
    # ========================================================

    def calculate_similarity(
        self,
        user_embedding,
        story_embedding
    ):

        if user_embedding is None:

            return 0.0


        similarity = cosine_similarity(
            user_embedding.reshape(1, -1),
            story_embedding.reshape(1, -1)
        )


        return float(
            similarity[0][0]
        )