
from app.database import SessionLocal
from app.embedding import generate_embedding
from app.retrieval import retrieve_chunks
from evaluation_cases import evaluation_cases
from app.reranker import rerank_chunks


db = SessionLocal()

# Aggregate metric collections
recall_scores = []
precision_scores = []
precision_at_1_before = []
precision_at_1_after = []

# Unanswerable query tracking
unanswerable_total = 0
unanswerable_false_positives = 0


try:
    for case in evaluation_cases:

        query = case["query"]
        expected = set(case["expected_chunks"])

        # 1. Generate query embedding
        query_embedding = generate_embedding(query)

        # 2. Retrieve chunks
        results = retrieve_chunks(
            db=db,
            query_embedding=query_embedding,
            limit=5,
            threshold=0.75,
            document_id=case.get("document_id")
        )

        print("\nRetrieved chunk distances:")

        for chunk, filename, distance in results:
            print(
                f"Chunk: {chunk.chunk_index} | "
                f"Distance: {distance:.4f}"
            )

        retrieved = {
            chunk.chunk_index
            for chunk, filename, distance in results
        }

        if case["answerable"] and expected:
            missing_chunks = expected - retrieved

            if missing_chunks:
                print("\n⚠️ FALSE NEGATIVE DETECTED")
                print(f"Query: {query}")
                print(f"Expected chunks: {sorted(expected)}")
                print(f"Retrieved chunks: {sorted(retrieved)}")
                print(f"Missing chunks: {sorted(missing_chunks)}")

        # 3. Display query information
        print(f"\nQuery: {query}")
        print(f"Expected chunks: {case['expected_chunks']}")
        print(f"Retrieved chunks: {sorted(retrieved)}")

        # 4. Evaluate retrieval metrics
        if case["answerable"] and expected:

            # Recall@5
            recall = len(expected & retrieved) / len(expected)
            recall_scores.append(recall)

            print(f"Recall@5: {recall:.2%}")

            # Precision@5
            precision = (
                len(expected & retrieved) / len(retrieved)
                if retrieved else 0
            )

            precision_scores.append(precision)

            print(f"Precision@5: {precision:.2%}")

        else:
            print("No expected chunks — checking for false positives")

            unanswerable_total += 1

            if retrieved:
                unanswerable_false_positives += 1
                print("False positive: Retrieved irrelevant chunks")
            else:
                print("Correctly returned no chunks")

        # 5. Precision@1 before reranking
        if results:
            before = (
                1 if results[0][0].chunk_index in expected else 0
            )

            print(f"Before Reranking, Precision@1: {before:.2%}")

        else:
            before = 0
            print("Before Reranking, Precision@1: N/A")

        # 6. Reranking
        ranked_results = rerank_chunks(query, results)

        reranked_chunks = [
            result[0][0].chunk_index
            for result in ranked_results
        ]

        print("Reranked chunks:", reranked_chunks)

        # 7. Precision@1 after reranking
        if reranked_chunks:
            after = (
                1 if reranked_chunks[0] in expected else 0
            )

            print(f"After Reranking, Precision@1: {after:.2%}")

        else:
            after = 0
            print("After Reranking, Precision@1: N/A")

        # Store Precision@1 metrics for answerable queries
        if case["answerable"] and expected:
            precision_at_1_before.append(before)
            precision_at_1_after.append(after)

        print("\n================================")


    # 8. Aggregate metrics
    avg_recall = (
        sum(recall_scores) / len(recall_scores)
        if recall_scores else 0
    )

    avg_precision = (
        sum(precision_scores) / len(precision_scores)
        if precision_scores else 0
    )

    avg_precision_at_1_before = (
        sum(precision_at_1_before) / len(precision_at_1_before)
        if precision_at_1_before else 0
    )

    avg_precision_at_1_after = (
        sum(precision_at_1_after) / len(precision_at_1_after)
        if precision_at_1_after else 0
    )

    false_positive_rate = (
        unanswerable_false_positives / unanswerable_total
        if unanswerable_total else 0
    )

    # 9. Final evaluation summary
    print("\n================================")
    print("AGGREGATE EVALUATION METRICS")
    print("================================")

    print(f"Average Recall@5: {avg_recall:.2%}")
    print(f"Average Precision@5: {avg_precision:.2%}")

    print(
        f"Average Precision@1 Before Reranking: "
        f"{avg_precision_at_1_before:.2%}"
    )

    print(
        f"Average Precision@1 After Reranking: "
        f"{avg_precision_at_1_after:.2%}"
    )

    print(f"False Positive Rate: {false_positive_rate:.2%}")

    print("\nUnanswerable Queries:")
    print(f"Total: {unanswerable_total}")
    print(f"False Positives: {unanswerable_false_positives}")

    print("\n================================")


finally:
    db.close()
