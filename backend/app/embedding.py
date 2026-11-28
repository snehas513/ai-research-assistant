from sentence_transformers import SentenceTransformer

try:
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
except Exception as e:
    raise RuntimeError(
        "Failed to load embedding model. Backend cannot start."
    ) from e


def generate_embedding(text: str) -> list[float]:
    embedding = model.encode(text)
    return embedding.tolist()