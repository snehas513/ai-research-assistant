
from app.llm import (
    evaluate_faithfulness,
    evaluate_answer_relevance,
    evaluate_answer_completeness,
    extract_essential_points,
)
from evaluator_validation_cases import evaluator_validation_cases


# print("\n========== FAITHFULNESS EVALUATION ==========")

# for case in evaluator_validation_cases:
#     result = evaluate_faithfulness(
#         context=case["context"],
#         answer=case["answer"]
#     )
#
#     expected = case["expected_faithful"]
#     actual = result["faithful"]
#
#     print(f"\nTest: {case['name']}")
#     print(f"Expected: {expected}")
#     print(f"Actual: {actual}")
#     print(f"Passed: {expected == actual}")
#     print(f"Unsupported claims: {result['unsupported_claims']}")
#     print(f"Explanation: {result['explanation']}")


# print("\n========== RELEVANCE EVALUATION ==========")

# for case in evaluator_validation_cases:
#     result = evaluate_answer_relevance(
#         query=case["query"],
#         context=case["context"],
#         answer=case["answer"]
#     )
#
#     expected = case["expected_relevant"]
#     actual = result["relevant"]
#
#     print(f"\nTest: {case['name']}")
#     print(f"Expected: {expected}")
#     print(f"Actual: {actual}")
#     print(f"Passed: {expected == actual}")
#     print(f"Missing aspects: {result['missing_aspects']}")
#     print(f"Explanation: {result['explanation']}")


# print("\n========== COMPLETENESS EVALUATION ==========")

# for case in evaluator_validation_cases:
#     result = evaluate_answer_completeness(
#         query=case["query"],
#         context=case["context"],
#         answer=case["answer"]
#     )
#
#     expected = case["expected_complete"]
#     actual = result["complete"]
#
#     print(f"\nTest: {case['name']}")
#     print(f"Expected: {expected}")
#     print(f"Actual: {actual}")
#     print(f"Passed: {expected == actual}")
#
#     print(f"Answerable from context: {result['answerable_from_context']}")
#     print(f"Explanation: {result['explanation']}")
#
#     for evaluation in result["evaluations"]:
#         print(f"Point: {evaluation['point']}")
#         print(f"Covered: {evaluation['covered']}")
#         print(f"Explanation: {evaluation['explanation']}")


print("\n========== ESSENTIAL-POINT EXTRACTION ==========")

for case in evaluator_validation_cases:
    result = extract_essential_points(
        query=case["query"],
        context=case["context"]
    )

    print(f"\nTest: {case['name']}")
    print(f"Answerable: {result['answerable_from_context']}")

    for point in result["essential_points"]:
        print(f"- {point}")


print("\n========== EXTRACTION CONSISTENCY TEST ==========")

case = next(
    case for case in evaluator_validation_cases
    if case["name"] == "incomplete_answer"
)

for attempt in range(3):
    result = extract_essential_points(
        query=case["query"],
        context=case["context"]
    )

    print(f"\nAttempt {attempt + 1}")
    print(f"Answerable: {result['answerable_from_context']}")

    for point in result["essential_points"]:
        print(f"- {point}")

# from app.llm import extract_essential_points

# query = "What is the difference between arrays and linked lists?"

# context = """
# Source: DSA_Interview_Roadmap_12_Weeks.pdf
# Page: 1
# Content: Checklist: Arrays I Strings I Hashing I Linked Lists I Stack I Queue I Binary Search I Trees I Heap I Backtracking I Graphs I DP I Greedy I Trie I Revision I
# """

# result = extract_essential_points(query, context)

# print("\nExtraction result:")
# print(result)