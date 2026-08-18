import joblib
import pandas as pd
import lightgbm as lgb

from sklearn.model_selection import GroupShuffleSplit


# ============================================================
# CONFIGURATION
# ============================================================

TRAINING_DATA_PATH = (
    "models/synthetic_ltr_training_data.pkl"
)

FEATURE_CONFIG_PATH = (
    "models/ltr_feature_config.pkl"
)

OUTPUT_MODEL_PATH = (
    "models/lightgbm_ltr_model_v2.pkl"
)


# ============================================================
# LOAD DATA
# ============================================================

print("====================================")
print("LIGHTGBM LTR V2 TRAINING")
print("====================================")

print()
print("Loading training data...")

df = pd.read_pickle(
    TRAINING_DATA_PATH
)


features = joblib.load(
    FEATURE_CONFIG_PATH
)["features"]


print(
    "Training rows:",
    len(df)
)

print(
    "Users:",
    df["user_id"].nunique()
)

print(
    "Features:",
    len(features)
)


# ============================================================
# VALIDATE FEATURES
# ============================================================

missing_features = [

    feature

    for feature in features

    if feature not in df.columns

]


if missing_features:

    raise ValueError(
        f"Missing features: {missing_features}"
    )


# ============================================================
# SORT BY USER
# ============================================================

df = df.sort_values(
    "user_id"
).reset_index(
    drop=True
)


# ============================================================
# FEATURE MATRIX
# ============================================================

X = df[
    features
].astype(float)


y = df[
    "relevance"
].astype(int)


groups = (
    df
    .groupby("user_id")
    .size()
    .tolist()
)


# ============================================================
# VALIDATION
# ============================================================

print()
print("====================================")
print("TRAINING DATA CHECK")
print("====================================")

print(
    "X shape:",
    X.shape
)

print(
    "Positive labels:",
    int(
        (y > 0).sum()
    )
)

print(
    "Zero labels:",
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


# ============================================================
# TRAIN / VALIDATION SPLIT BY USER
# ============================================================

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)


train_indices, validation_indices = next(
    splitter.split(
        X,
        y,
        groups=df["user_id"]
    )
)


X_train = X.iloc[
    train_indices
]

y_train = y.iloc[
    train_indices
]


X_validation = X.iloc[
    validation_indices
]

y_validation = y.iloc[
    validation_indices
]


train_users = df.iloc[
    train_indices
][
    "user_id"
]


validation_users = df.iloc[
    validation_indices
][
    "user_id"
]


groups_train = (
    train_users
    .groupby(train_users)
    .size()
    .tolist()
)


groups_validation = (
    validation_users
    .groupby(validation_users)
    .size()
    .tolist()
)


print()
print("====================================")
print("USER-BASED SPLIT")
print("====================================")

print(
    "Training users:",
    train_users.nunique()
)

print(
    "Validation users:",
    validation_users.nunique()
)

print(
    "Training rows:",
    len(X_train)
)

print(
    "Validation rows:",
    len(X_validation)
)

print(
    "Training groups:",
    groups_train
)

print(
    "Validation groups:",
    groups_validation
)


# ============================================================
# LIGHTGBM RANKER
# ============================================================

print()
print("====================================")
print("TRAINING LIGHTGBM")
print("====================================")


ranker = lgb.LGBMRanker(

    objective="lambdarank",

    metric="ndcg",

    ndcg_at=[5, 10],

    learning_rate=0.05,

    n_estimators=150,

    num_leaves=15,

    max_depth=-1,

    min_child_samples=10,

    subsample=0.9,

    colsample_bytree=0.9,

    reg_alpha=0.1,

    reg_lambda=0.1,

    random_state=42,

    verbosity=-1

)


ranker.fit(

    X_train,

    y_train,

    group=groups_train,

    eval_set=[
        (X_validation, y_validation)
    ],

    eval_group=[
        groups_validation
    ],

    callbacks=[
        lgb.early_stopping(
            20,
            verbose=True
        )
    ]

)


# ============================================================
# SAVE MODEL
# ============================================================

print()
print("====================================")
print("SAVING MODEL")
print("====================================")


joblib.dump(
    ranker,
    OUTPUT_MODEL_PATH
)


joblib.dump(
    {
        "features": features
    },
    "models/ltr_feature_config_v2.pkl"
)


print(
    "Model saved:",
    OUTPUT_MODEL_PATH
)

print(
    "Feature configuration saved:",
    "models/ltr_feature_config_v2.pkl"
)


# ============================================================
# TRAINING SUMMARY
# ============================================================

print()
print("====================================")
print("TRAINING COMPLETE")
print("====================================")

print(
    "Model:",
    type(ranker).__name__
)

print(
    "Features:",
    ranker.n_features_in_
)

print(
    "Trees:",
    ranker.booster_.num_trees()
)

print(
    "Best iteration:",
    ranker.best_iteration_
)

print(
    "====================================")