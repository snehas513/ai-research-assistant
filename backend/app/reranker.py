from sentence_transformers import CrossEncoder

try:
    model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    # comparison_model = CrossEncoder(
    #     "cross-encoder/ms-marco-MiniLM-L-12-v2"
    # )

except Exception as e:
    raise RuntimeError(
        "Failed to load reranker model. Backend cannot start."
    ) from e

def rerank_chunks(query: str, results: list):
    pairs = [
        (query, result[0].content)
        for result in results
    ]

    scores = model.predict(pairs)

    # for result, score in zip(results, scores):
    #     print(
    #         f"Chunk: {result[0].chunk_index} | "
    #         f"Score: {score:.4f}"
    #     )

    # comparison_scores = comparison_model.predict(pairs)

    # print("\nComparison model scores:")

    # for result, score in zip(results, comparison_scores):
    #     print(
    #         f"Chunk: {result[0].chunk_index} | "
    #         f"Score: {score:.4f}"
    #     )

    ranked_results = sorted(
        zip(results, scores),
        key=lambda item: item[1],
        reverse=True
    )

    return ranked_results
