import time
import uuid
from collections import Counter
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from .models import ChatRequest
from .classifier import classify_prompt
from .router import route_request

app = FastAPI(title="GovernAI", description="Control layer for enterprise AI usage")
DASHBOARD = Path(__file__).resolve().parent.parent / "index.html"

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


@app.get("/", include_in_schema=False)
async def dashboard():
    return FileResponse(DASHBOARD)


@app.get("/audit")
async def audit():
    """Last 20 routing decisions, most recent first."""
    return {"entries": AUDIT_LOG[-20:][::-1]}


@app.get("/stats")
async def stats():
    """Aggregated metrics since the server started."""
    total = len(AUDIT_LOG)
    by_level = Counter(e["sensitivity"] for e in AUDIT_LOG)
    by_dest = Counter(e["destination"] for e in AUDIT_LOG)
    return {
        "total_requests": total,
        "sensitive_rate": round(100 * by_level["SENSITIVE"] / total) if total else 0,
        "blocked": by_level["BLOCKED"],
        "by_sensitivity": dict(by_level),
        "by_destination": dict(by_dest),
    }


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