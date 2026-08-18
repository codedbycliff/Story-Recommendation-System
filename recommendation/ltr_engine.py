import joblib
import pandas as pd


class LightGBMRecommendationRanker:

    # =========================================================
    # INITIALIZE
    # =========================================================

    def __init__(self):

        print("Loading LightGBM model...")

        # -----------------------------------------------------
        # V2 MODEL
        # -----------------------------------------------------

        self.model = joblib.load(
            "models/lightgbm_ltr_model_v2.pkl"
        )

        # -----------------------------------------------------
        # V2 FEATURE CONFIGURATION
        # -----------------------------------------------------

        self.features = joblib.load(
            "models/ltr_feature_config_v2.pkl"
        )["features"]

        print(
            "LightGBM V2 model loaded successfully."
        )

        print(
            "Features:",
            len(self.features)
        )


    # =========================================================
    # RANK STORIES
    # =========================================================

    def rank(
        self,
        feature_df,
        top_n=10
    ):

        # -----------------------------------------------------
        # Empty dataframe
        # -----------------------------------------------------

        if feature_df is None:

            return pd.DataFrame()


        if feature_df.empty:

            return feature_df


        # -----------------------------------------------------
        # Validate features
        # -----------------------------------------------------

        missing_features = [

            feature

            for feature in self.features

            if feature not in feature_df.columns

        ]


        if missing_features:

            raise ValueError(
                "Missing LightGBM features: "
                + str(missing_features)
            )


        # -----------------------------------------------------
        # Prepare model input
        # -----------------------------------------------------

        X = feature_df[
            self.features
        ].astype(float)


        # -----------------------------------------------------
        # Generate ranking scores
        # -----------------------------------------------------

        scores = self.model.predict(
            X
        )


        # -----------------------------------------------------
        # Copy dataframe
        # -----------------------------------------------------

        ranked_df = feature_df.copy()


        ranked_df[
            "ranking_score"
        ] = scores


        # -----------------------------------------------------
        # Sort by LightGBM score
        # -----------------------------------------------------

        ranked_df = (
            ranked_df
            .sort_values(
                "ranking_score",
                ascending=False
            )
            .reset_index(
                drop=True
            )
        )


        # -----------------------------------------------------
        # Return top N
        # -----------------------------------------------------

        return ranked_df.head(
            top_n
        )