from database import get_engine
from recommender import StoryRecommender


engine = get_engine()

recommender = StoryRecommender()

recommendations = recommender.recommend(
    user_id="user001",
    top_n=10
)


# ============================================================
# LOAD USER HISTORY
# ============================================================

query = """
SELECT story_id
FROM reading_history
WHERE user_id = %(user_id)s
"""

import pandas as pd

history_df = pd.read_sql(
    query,
    engine,
    params={
        "user_id": "user001"
    }
)


read_ids = set(
    history_df["story_id"].tolist()
)


recommended_ids = set(
    recommendations["story_id"].tolist()
)


# ============================================================
# CHECK
# ============================================================

overlap = (
    read_ids &
    recommended_ids
)


print()
print("====================================")
print("READ-STORY EXCLUSION TEST")
print("====================================")

print(
    "Already read:",
    sorted(read_ids)
)

print(
    "Recommended:",
    sorted(recommended_ids)
)

print(
    "Overlap:",
    sorted(overlap)
)

print("====================================")


if len(overlap) == 0:

    print(
        "PASS: Already-read stories are excluded."
    )

else:

    print(
        "FAIL: An already-read story was recommended."
    )