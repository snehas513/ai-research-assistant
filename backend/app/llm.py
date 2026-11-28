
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
