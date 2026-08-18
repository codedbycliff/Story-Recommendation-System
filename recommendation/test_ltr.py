from ltr_engine import LightGBMRecommendationRanker


ranker = LightGBMRecommendationRanker()


print("====================================")
print("LIGHTGBM TEST SUCCESSFUL")
print("====================================")

print("Features used by the model:")

for feature in ranker.features:

    print(
        " -",
        feature
    )

print("====================================")