import time
import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import ChatRequest
from .classifier import classify_prompt
from .router import route_request

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

AUDIT_LOG = []


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/audit")
async def audit():
    return AUDIT_LOG[-20:]


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    """
    Drop-in replacement for OpenAI's /v1/chat/completions.
    Employees point their AI tools here instead of directly to OpenAI.
    """

    request_id = str(uuid.uuid4())[:8]
    start_time = time.time()

    prompt_text = " ".join(
        m.content for m in request.messages if isinstance(m.content, str)
    )

    classification = classify_prompt(prompt_text)

    response = await route_request(request, classification)
    destination = response["governai_metadata"]["destination"]

    elapsed = round(time.time() - start_time, 3)

    log_entry = {
        "id": request_id,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sensitivity": classification.level,
        "categories": classification.categories,
        "destination": destination,
        "latency_ms": int(elapsed * 1000),
        "prompt_preview": prompt_text[:80] + "..." if len(prompt_text) > 80 else prompt_text,
        "blocked": classification.level == "BLOCKED",
    }

    AUDIT_LOG.append(log_entry)

    return response