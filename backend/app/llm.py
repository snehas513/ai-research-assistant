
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

        return result["response"]

    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as error:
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