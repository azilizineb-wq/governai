"""
GovernAI Router — routes requests to the right AI environment
based on sensitivity classification.
"""

import os
import httpx
from .classifier import Classification
from .models import ChatRequest


ROUTING_TABLE: dict[str, str] = {
    "STANDARD": "external",
    "RESTRICTED": "sovereign",
    "SENSITIVE": "local",
}


def _mock_response(content: str, destination: str, classification: Classification) -> dict:
    return {
        "id": f"governai-{destination}-mock",
        "object": "chat.completion",
        "model": f"governai-{destination}",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
        "governai_metadata": {
            "destination": destination,
            "sensitivity": classification.level,
            "categories": classification.categories,
        },
    }


async def _call_ollama(content: str) -> str:
    import os
    import httpx

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    model = os.getenv("DEFAULT_LOCAL_MODEL", "mistral:latest")

    try:
        timeout = httpx.Timeout(120.0, connect=10.0)

        async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
            response = await client.post(
                f"{ollama_url}/api/chat",
                json={
                    "model": model,
                    "messages": [
                        {"role": "user", "content": content}
                    ],
                    "stream": False,
                },
            )

            print("OLLAMA STATUS:", response.status_code)
            print("OLLAMA RAW TEXT:", response.text)

            response.raise_for_status()

            data = response.json()
            print("DEBUG OLLAMA JSON:", data)

            return data.get("message", {}).get("content", "No response from local model.")

    except Exception as e:
        print("OLLAMA ERROR TYPE:", type(e).__name__)
        print("OLLAMA ERROR REPR:", repr(e))
        return f"[Local Mistral unavailable: {type(e).__name__}]"


async def _call_openai(content: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "[OpenAI unavailable: missing OPENAI_API_KEY]"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json={
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "user", "content": content}
                    ],
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    except Exception as e:
        print("OPENAI ERROR:", str(e))
        return f"[OpenAI unavailable: {str(e)}]"


async def route_request(request: ChatRequest, classification: Classification) -> dict:
    destination = ROUTING_TABLE.get(classification.level, "external")
    user_content = request.messages[-1].content

    print(f"[GovernAI] {classification.level} → {destination}")

    if destination == "local":
        content = await _call_ollama(user_content)
    else:
        content = await _call_openai(user_content)

    return _mock_response(
        content=content,
        destination=destination,
        classification=classification,
    )