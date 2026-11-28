from app.database import SessionLocal
from app.embedding import generate_embedding
from app.retrieval import retrieve_chunks
from evaluation_cases import evaluation_cases
from app.reranker import rerank_chunks

db = SessionLocal()

try:
    for case in evaluation_cases:
        query = case["query"]

        query_embedding = generate_embedding(query)

        results = retrieve_chunks(
            db=db,
            query_embedding=query_embedding,
            limit=5,
            threshold=0.75,
            # document_id="08750849-9164-4654-8af8-2b97873e3cb7"
            # document_id="bfd749bb-40d8-4ad2-ba61-1d5dab005f27"
            document_id=case.get("document_id")
        )

        expected = set(case["expected_chunks"])
        retrieved = set(chunk.chunk_index for chunk, filename, distance in results)

        if expected:
            recall = len(expected & retrieved) / len(expected)
            print(f"Recall@5: {recall:.2%}")
        else:
            print("No expected chunks — checking for false positives")

        if retrieved:
            precision = len(expected & retrieved) / len(retrieved)
            print(f"Precision@5: {precision:.2%}")
        else:
            print("Precision@5: N/A (no chunks retrieved)")

        if results:
            first_chunk = results[0][0].chunk_index

            precision_at_1 = (
                1 if first_chunk in expected else 0
            )

            print(
                f"Before Reranking, Precision@1: {precision_at_1:.2%}"
            )
        else:
            print("Before Reranking, Precision@1: N/A")
        

        print(f"\nQuery: {query}")
        print(f"Expected chunks: {case['expected_chunks']}")
        print(f"Retrieved chunks: {[chunk.chunk_index for chunk, filename, distance in results]}")

        ranked_results = rerank_chunks(query, results)

        reranked_chunks = [
            result[0][0].chunk_index
            for result in ranked_results
        ]

        print("Reranked chunks:", reranked_chunks)

        if reranked_chunks:
            precision_at_1 = (
                1 if reranked_chunks[0] in expected else 0
            )
            print(f"Precision@1: {precision_at_1:.2%}")
        else:
            print("Precision@1: N/A (no chunks retrieved)")


        print("\n ============================== \n")
finally:
    db.close()