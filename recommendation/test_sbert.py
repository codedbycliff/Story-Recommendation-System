from sbert_engine import SBERTRecommendationEngine


engine = SBERTRecommendationEngine()


embedding = engine.create_embedding(
    "A mysterious adventure story"
)


print("====================================")
print("SBERT TEST SUCCESSFUL")
print("====================================")
print("Embedding shape:", embedding.shape)
print("====================================")