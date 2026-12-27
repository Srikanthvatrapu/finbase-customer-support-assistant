
from app.services.embedding_service import (
    generate_embeddings,
    generate_query_embedding
)


sample_texts = [
    "Fixed deposits are savings products with a fixed tenure.",
    "UPI enables instant digital payments.",
    "Personal loans provide funds to eligible borrowers."
]


print("\nGenerating sample embeddings...")

embeddings = generate_embeddings(sample_texts)

print("\n========== EMBEDDING RESULTS ==========")

print("Number of embeddings:", len(embeddings))

if embeddings:
    print("Vector dimensions:", len(embeddings[0]))
    print("First vector preview:", embeddings[0][:5])

query = "What is a fixed deposit?"

query_embedding = generate_query_embedding(query)

print("\nQuery:", query)
print("Query vector dimensions:", len(query_embedding))

print("\nEmbedding test completed.")
