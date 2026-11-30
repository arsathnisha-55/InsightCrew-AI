import requests
from typing import List

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_LLM_MODEL = "qwen2.5:3b"
DEFAULT_EMBED_MODEL = "nomic-embed-text"


def generate_response(
    prompt: str,
    system_prompt: str = "You are a helpful data analyst assistant.",
    model_name: str = DEFAULT_LLM_MODEL,
    temperature: float = 0.0,
) -> dict:
    """Call local Ollama chat API deterministically and return text + token/latency metrics."""
    url = f"{OLLAMA_BASE_URL}/api/chat"
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {"temperature": temperature},
    }
    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()

    return {
        "content": data["message"]["content"],
        "prompt_tokens": data.get("prompt_eval_count", 0),
        "completion_tokens": data.get("eval_count", 0),
    }


def get_embedding(text: str, model_name: str = DEFAULT_EMBED_MODEL) -> List[float]:
    """Convert a text string into a 768-dimension vector using local Ollama."""
    url = f"{OLLAMA_BASE_URL}/api/embeddings"
    response = requests.post(url, json={"model": model_name, "prompt": text}, timeout=60)
    response.raise_for_status()
    return response.json()["embedding"]


if __name__ == "__main__":
    print("1. Testing Local Chat Model (qwen2.5:3b)...")
    res = generate_response("Say 'InsightCrew LLM ready!' in one short sentence.")
    print(f"Response: {res['content']} (Tokens: {res['prompt_tokens'] + res['completion_tokens']})")

    print("\n2. Testing Local Embedding Model (nomic-embed-text)...")
    vec = get_embedding("Q3 regional sales grew by 18%.")
    print(f"Embedding success! Dimensions: {len(vec)}")