import os
import joblib
import numpy as np


# ============================================================
# PROJECT ROOT
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


# ============================================================
# MODEL PATHS
# ============================================================

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "lightgbm_ltr_model.pkl"
)

FEATURE_CONFIG_PATH = os.path.join(
    BASE_DIR,
    "models",
    "ltr_feature_config.pkl"
)


# ============================================================
# LIGHTGBM RANKER
# ============================================================

class LightGBMRecommendationRanker:

    def __init__(self):

        print("Loading LightGBM model...")

        self.model = joblib.load(
            MODEL_PATH
        )

        self.feature_config = joblib.load(
            FEATURE_CONFIG_PATH
        )

        self.features = (
            self.feature_config["features"]
        )

        print(
            "LightGBM model loaded successfully."
        )


    # ========================================================
    # RANK STORIES
    # ========================================================

    def rank(self, dataframe):

        data = dataframe.copy()

        X = data[
            self.features
        ].copy()

        X = X.replace(
            [np.inf, -np.inf],
            np.nan
        )

        X = X.fillna(0)

        data["ranking_score"] = (
            self.model.predict(X)
        )

        return data.sort_values(
            "ranking_score",
            ascending=False
        )