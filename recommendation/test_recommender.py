from recommendation.recommender import StoryRecommender


# ============================================================
# INITIALIZE ENGINE
# ============================================================

recommender = StoryRecommender()


# ============================================================
# GENERATE RECOMMENDATIONS
# ============================================================

recommendations = (
    recommender.recommend(
        user_id="user001",
        top_n=10
    )
)


# ============================================================
# FINAL RESULT
# ============================================================

print()
print("====================================")
print("RECOMMENDATION TEST COMPLETE")
print("====================================")

print(
    "Recommendations returned:",
    len(recommendations)
)

print("====================================")