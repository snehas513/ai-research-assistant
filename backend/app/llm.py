
import json
import urllib.request


OLLAMA_URL = "http://host.docker.internal:11434/api/generate"
MODEL_NAME = "gemma3:4b"


class LLMUnavailableError(Exception):
    pass


def generate_answer(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read())

        if (
            not isinstance(result, dict)
            or not isinstance(result.get("response"), str)
            or not result["response"].strip()
        ):
            raise LLMUnavailableError(
                "Ollama returned an empty or invalid response."
            )

        return result["response"]

    except LLMUnavailableError:
        raise

    except (
        urllib.error.URLError,
        TimeoutError,
        json.JSONDecodeError,
        KeyError
    ) as error:
        raise LLMUnavailableError(
            "The AI service is currently unavailable or returned an invalid response."
        ) from error


def generate_document_summary(document_text: str) -> str:
    prompt = f"""
    You are a document summarization assistant.

    Read the following document content and create a concise summary.

    Include:
    1. What the document is about.
    2. Its main topics.
    3. Its overall purpose.

    Rules:
    - Use only information present in the document.
    - Do not invent information.
    - Keep the summary concise and informative.

    Document content:
    {document_text}

    Summary:
    """

    return generate_answer(prompt)


def classify_query_intent(query: str) -> str:
    prompt = f"""
    Classify the user's question into one of two categories.

    OVERVIEW:
    The user wants to understand the document as a whole,
    its purpose, summary, or main topics.

    SPECIFIC:
    The user asks about a particular concept, detail,
    fact, section, or topic.

    Return exactly one word: OVERVIEW or SPECIFIC.

    Question: {query}
    """

    result = generate_answer(prompt).strip().upper()

    if result == "OVERVIEW":
        return "overview"

    return "specific"


def evaluate_faithfulness(context: str, answer: str) -> dict:
    prompt = f"""
    You are evaluating the faithfulness of an AI-generated answer.

    Your task is to determine whether every factual claim
    in the answer is supported by the provided context.

    Rules:
    1. Use only the provided context as evidence.
    2. Do not use outside knowledge.
    3. A claim is supported if it is explicitly stated
       or reasonably implied by the context.
    4. Treat absolute claims such as "always", "never",
       "guarantees", and "cannot happen" with special care.
       Mark them unsupported unless the context explicitly
       supports that level of certainty.
    5. An answer can be incomplete but still faithful.
    6. An abstention is faithful if it does not make
       unsupported factual claims.
    7. Identify every unsupported factual claim.
    8. If even one factual claim is unsupported,
       "faithful" must be false.
       If all factual claims are supported,
       "faithful" must be true.

    Return ONLY valid JSON in this exact format:
    {{
        "faithful": true,
        "unsupported_claims": [],
        "explanation": "Brief explanation"
    }}

    Context:
    {context}

    Generated answer:
    {answer}
    """

    response = generate_answer(prompt)
    response = response.strip()

    if response.startswith("```"):
        response = response.removeprefix("```json").removeprefix("```")
        response = response.removesuffix("```").strip()

    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        raise ValueError(
            f"Faithfulness evaluator returned invalid JSON: {response}"
        )

    if not isinstance(result.get("faithful"), bool):
        raise ValueError("Invalid faithfulness evaluation result")

    return result


def evaluate_answer_relevance(
    query: str,
    context: str,
    answer: str
) -> dict:

    prompt = f"""
    You are evaluating the relevance of an AI-generated answer.

    Determine whether the answer appropriately addresses
    the user's question using the available context.

    Rules:
        1. Evaluate relevance using the question AND the provided context.
        2. First determine whether the context contains enough information
           to answer the question.
        3. If the context does not contain the requested information
           and the answer appropriately abstains, mark it relevant.
        4. If the context contains only partial information, evaluate
           whether the answer covers all essential information available.
        5. Do not expect explanations, comparisons, or details that
           are absent from the context.
        6. Do not use outside knowledge to identify missing aspects.
        7. An answer that ignores available relevant information
           should be marked not relevant.
        8. Do not evaluate factual correctness or faithfulness.
        9. List only omissions that are supported by the context.
        10. If no supported information is missing, return an empty list.
        11. Do not confuse related but distinct concepts.
            For example, records shifting between pages due to
            concurrent inserts or deletes is a consistency issue.
            It does not explain why large OFFSET values are
            computationally expensive unless the context explicitly
            establishes that connection.

    Return ONLY valid JSON in this exact format:
    {{
        "relevant": true,
        "missing_aspects": [],
        "explanation": "Brief explanation"
    }}

    Question:
    {query}

    Context:
    {context}

    Generated answer:
    {answer}
    """

    response = generate_answer(prompt).strip()

    if response.startswith("```"):
        response = response.removeprefix("```json")
        response = response.removeprefix("```")
        response = response.removesuffix("```").strip()

    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        raise ValueError(
            f"Answer relevance evaluator returned invalid JSON: {response}"
        )

    if not isinstance(result.get("relevant"), bool):
        raise ValueError("Invalid answer relevance evaluation result")

    return result


def extract_essential_points(query: str, context: str) -> dict:

    prompt = f"""
    You are identifying relevant source statements for evaluating
    the completeness of an AI-generated answer.

    Your task is to extract all statements from the context
    that contain information relevant to the user's question.

    Rules:
        1. Read the entire context before extracting statements.
        2. Use only information explicitly present in the context.
        3. Extract relevant statements as written in the context.
        4. Preserve the original wording and meaning.
        5. Do not summarize, rewrite, or combine statements.
        6. Do not omit relevant conditions, qualifications,
           examples, or benefits.
        7. Exclude statements unrelated to the question.
        8. Do not use outside knowledge.
        9. Avoid duplicate statements.
        10. If no relevant information exists, return an empty
            list and set answerable_from_context to false.
        11. If relevant information exists, set
            answerable_from_context to true.

    Return ONLY valid JSON in this exact format:
    {{
        "essential_points": [
            "Relevant source statement one",
            "Relevant source statement two"
        ]
    }}

    Question:
    {query}

    Context:
    {context}
    """

    response = generate_answer(prompt).strip()

    if response.startswith("```"):
        response = response.removeprefix("```json")
        response = response.removeprefix("```")
        response = response.removesuffix("```").strip()

    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        raise ValueError(
            f"Essential-point extraction returned invalid JSON: {response}"
        )

    if not isinstance(result.get("essential_points"), list):
        raise ValueError("Invalid essential points result")

    if not all(
        isinstance(point, str) and point.strip()
        for point in result["essential_points"]
    ):
        raise ValueError("Invalid essential point")

    return {
        "answerable_from_context": bool(result["essential_points"]),
        "essential_points": result["essential_points"]
    }


def evaluate_answer_completeness(
    query: str,
    context: str,
    answer: str
) -> dict:

    if not context.strip():
        return {
            "answerable_from_context": False,
            "complete": True,
            "evaluations": [],
            "explanation": (
                "No relevant context was retrieved. "
                "The answer appropriately abstains."
            )
        }

    prompt = f"""
    You are evaluating the completeness of an AI-generated answer.

    Your task is to determine whether the answer covers the
    essential information available in the provided context
    that is relevant to the user's question.

    Rules:
        1. Use only the provided context to identify essential
           information. Do not use outside knowledge.
        2. Identify essential factual points that provide actual
           information needed to answer the question. A topic name,
           heading, checklist item, or brief mention alone is not
           sufficient information to make the question answerable.
        3. Check whether the generated answer communicates
           each essential point.
        4. Accept different wording, synonyms, and equivalent
           explanations.
        5. Do not require every example or supporting detail.
        6. Do not penalize the answer for omitting information
           that is irrelevant to the question.
        7. If the context contains relevant information but
           the answer ignores it, mark the answer incomplete.
        8. If the context does not contain information needed
           to answer the question, an appropriate abstention
           is complete.
        9. If relevant information is available but the answer
           abstains, mark it incomplete.
        10. An answer must not be considered complete when
            essential points are missing.
        11. Do not evaluate factual correctness or faithfulness.
        12. Do not use an expected answer or reference answer.
        13. Identify every distinct essential point in the context
            that is relevant to the question. Do not stop after
            identifying the main mechanism.
        14. Do not combine separate essential details into one
            point if they require different information in the answer.
        15. If any essential point is not covered, complete
            must be false.
        16. Complete must be true only when all essential
            points are covered.

    Return ONLY valid JSON in this exact format:
    {{
        "answerable_from_context": true,
        "complete": true,
        "evaluations": [
            {{
                "point": "An essential factual point from the context",
                "covered": true,
                "explanation": "Brief explanation"
            }}
        ],
        "explanation": "Brief overall explanation"
    }}

    Question:
    {query}

    Context:
    {context}

    Generated answer:
    {answer}
    """

    response = generate_answer(prompt).strip()

    if response.startswith("```"):
        response = response.removeprefix("```json")
        response = response.removeprefix("```")
        response = response.removesuffix("```").strip()

    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        raise ValueError(
            f"Answer completeness evaluator returned invalid JSON: {response}"
        )

    if not isinstance(result.get("answerable_from_context"), bool):
        raise ValueError("Invalid answerability evaluation result")

    if not isinstance(result.get("complete"), bool):
        raise ValueError("Invalid completeness evaluation result")

    if not isinstance(result.get("evaluations"), list):
        raise ValueError("Invalid answer completeness evaluation result")

    for evaluation in result["evaluations"]:
        if (
            not isinstance(evaluation, dict)
            or not isinstance(evaluation.get("covered"), bool)
        ):
            raise ValueError("Invalid point evaluation result")

    return result
