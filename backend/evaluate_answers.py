from app.database import SessionLocal
from app.embedding import generate_embedding
from app.retrieval import retrieve_chunks
from app.reranker import rerank_chunks
from app.llm import (
    generate_answer,
    evaluate_faithfulness,
    evaluate_answer_relevance,
    evaluate_answer_completeness,
)
from evaluation_cases import evaluation_cases

db = SessionLocal()

top_k = 2

total_questions = 0
faithful_answers = 0
relevant_answers = 0

# Completeness evaluation counters
completeness_points_total = 0
completeness_points_covered = 0
fully_complete_answers = 0
completeness_eval_questions = 0

# Retrieval evaluation counters
retrieval_recall_total = 0
reranking_recall_total = 0
retrieval_eval_questions = 0

try:
    for case in evaluation_cases:
        query = case["query"]

        print(f"\nQuestion: {query}")
        print(f"Expected answer: {case.get('expected_answer')}")

        query_embedding = generate_embedding(query)

        results = retrieve_chunks(
            db=db,
            query_embedding=query_embedding,
            limit=5,
            threshold=0.75,
            document_id=case.get("document_id")
        )

        print("\nRetrieved candidates (before reranking):")

        for chunk, filename, distance_value in results:
            print(
                f"Chunk index: {chunk.chunk_index}, "
                f"Distance: {distance_value:.4f}, "
                f"File: {filename}"
            )

        # Evaluate retrieval and reranking recall
        expected_chunks = set(case.get("expected_chunks", []))

        if case.get("answerable") and expected_chunks:
            retrieved_chunks = {
                chunk.chunk_index
                for chunk, filename, distance in results
            }

            retrieval_recall = (
                len(expected_chunks & retrieved_chunks)
                / len(expected_chunks)
            )

            retrieval_recall_total += retrieval_recall

            if results:
                ranked_results = rerank_chunks(query, results)
                selected_results = ranked_results[:top_k]

                selected_chunks = {
                    result[0].chunk_index
                    for result, score in selected_results
                }

                reranking_recall = (
                    len(expected_chunks & selected_chunks)
                    / len(expected_chunks)
                )

                results = [
                    result for result, score in selected_results
                ]

            else:
                reranking_recall = 0

            reranking_recall_total += reranking_recall
            retrieval_eval_questions += 1

            print(f"Recall@5: {retrieval_recall:.2%}")
            print(f"Recall@2: {reranking_recall:.2%}")

        elif results:
            ranked_results = rerank_chunks(query, results)

            results = [
                result
                for result, score in ranked_results[:top_k]
            ]

        # Build context and generate answer
        if not results:
            context = ""
            answer = (
                "I couldn't find relevant information "
                "in the uploaded documents."
            )

        else:
            context = ""

            for chunk, filename, distance_value in results:
                context += f"""
                Source: {filename}
                Page: {chunk.page_number}
                Content: {chunk.content}
                ---
                """

            prompt = f"""
            You are an AI research assistant.

            Answer the user's question using only the provided context.

            Before answering, verify that the context contains enough information to answer the specific question.

            A mention of a topic alone is not sufficient evidence.

            If the context only mentions the topics but does not provide the information needed to answer the question, abstain and say:
            "I couldn't find relevant information in the uploaded documents."

            Do not invent facts, assumptions, explanations, or citations. Do not use outside knowledge.

            Cover all relevant aspects of the question using the information available in the context.

            Identify the key problem or concept in the question.

            Include the relevant supporting information from the context, such as causes, mechanisms, and solutions, when available.

            Do not provide only a general conclusion if the context contains specific details needed to explain the answer.

            When comparing multiple approaches, explain their key differences, advantages, and disadvantages where the context provides that information.

            If the context supports only part of the question, clearly explain what it supports and identify what information is missing. Do not fill the gaps using outside knowledge.

            Keep the answer clear, direct, and appropriately detailed.

            Context:
            {context}

            Question:
            {query}

            Answer:
            """

            answer = generate_answer(prompt)

            print("\nRetrieved context:")
            print(context)

        # Evaluate faithfulness
        faithfulness_result = evaluate_faithfulness(
            context,
            answer
        )

        print("\nFaithfulness Evaluation:")
        print(f"Faithful: {faithfulness_result['faithful']}")
        print(
            f"Unsupported claims: "
            f"{faithfulness_result['unsupported_claims']}"
        )
        print(
            f"Explanation: "
            f"{faithfulness_result['explanation']}"
        )

        print(f"\nGenerated answer: {answer}")

        # Evaluate answer relevance
        relevance_result = evaluate_answer_relevance(
            query=query,
            context=context,
            answer=answer
        )

        print("\nAnswer Relevance Evaluation:")
        print(f"Relevant: {relevance_result['relevant']}")
        print(f"Missing aspects: {relevance_result['missing_aspects']}")
        print(f"Explanation: {relevance_result['explanation']}")

        total_questions += 1

        if faithfulness_result["faithful"]:
            faithful_answers += 1

        if relevance_result["relevant"]:
            relevant_answers += 1

        # Evaluate answer completeness
        completeness_result = evaluate_answer_completeness(
            query=query,
            context=context,
            answer=answer
        )

        print("\nAnswer Completeness Evaluation:")

        for item in completeness_result["evaluations"]:
            print(f"Point: {item['point']}")
            print(f"Covered: {item['covered']}")
            print(f"Explanation: {item['explanation']}")
            print("-" * 40)

        evaluations = completeness_result["evaluations"]

        if evaluations:
            completeness_eval_questions += 1

            completeness_points_total += len(evaluations)

            covered_points = sum(
                1 for item in evaluations
                if item["covered"]
            )

            completeness_points_covered += covered_points

            if covered_points == len(evaluations):
                fully_complete_answers += 1

        else:
            print(
                f"WARNING: No completeness points generated for: {query}"
            )

        print("-" * 60)

    # Evaluation summary
    print("\n========== EVALUATION SUMMARY ==========")

    print(f"Total Questions: {total_questions}")

    if total_questions > 0:
        faithfulness_rate = (
            faithful_answers / total_questions
        ) * 100

        relevance_rate = (
            relevant_answers / total_questions
        ) * 100

        print(f"Faithfulness Rate: {faithfulness_rate:.2f}%")
        print(f"Answer Relevance Rate: {relevance_rate:.2f}%")

    print(
        f"Completeness Evaluated Questions: "
        f"{completeness_eval_questions}"
    )

    if completeness_points_total > 0:
        completeness_rate = (
            completeness_points_covered
            / completeness_points_total
        ) * 100

        print(
            f"Point-level Completeness: "
            f"{completeness_rate:.2f}%"
        )

    if completeness_eval_questions > 0:
        fully_complete_rate = (
            fully_complete_answers / completeness_eval_questions
        ) * 100

        print(
            f"Fully Complete Answer Rate: "
            f"{fully_complete_rate:.2f}%"
        )

    if retrieval_eval_questions > 0:
        retrieval_recall_rate = (
            retrieval_recall_total / retrieval_eval_questions
        ) * 100

        reranking_recall_rate = (
            reranking_recall_total / retrieval_eval_questions
        ) * 100

        print(
            f"Retrieval Recall@5: "
            f"{retrieval_recall_rate:.2f}%"
        )

        print(
            f"Reranking Recall@2: "
            f"{reranking_recall_rate:.2f}%"
        )

    print("========================================")

finally:
    db.close()