# GovernAI — MVP

> Real-time control layer for enterprise AI usage.  
> Every request inspected, classified, and routed to the right environment.

---

## How it works

```
Employee → GovernAI Proxy → classify → route → AI Model
                              ↓
                    STANDARD   → External (OpenAI)
                    RESTRICTED → Sovereign cloud (Azure EU / OVH)
                    SENSITIVE  → Local / on-premise model
                    BLOCKED    → Rejected immediately
```

GovernAI is a **drop-in proxy**: employees point their AI tools at GovernAI instead of OpenAI directly. Zero friction adoption.

---

## Quickstart

```bash
# 1. Clone and install
git clone https://github.com/your-org/governai
cd governai
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Add your OPENAI_API_KEY to .env

# 3. Run
python run.py

# 4. Test the classifier (no server needed)
python demo.py
```

Server starts at `http://localhost:8000`

---

## API

### POST `/v1/chat/completions`
Drop-in replacement for OpenAI's endpoint. Same request format.

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Review this NDA contract..."}]
  }'
```

Response includes `governai_metadata` with routing decision:
```json
{
  "choices": [...],
  "governai_metadata": {
    "destination": "local (secure)",
    "sensitivity": "SENSITIVE"
  }
}
```

### GET `/audit`
Returns the last 50 routing decisions with sensitivity levels.

### GET `/stats`
Aggregated stats: % sensitive requests, routing breakdown, blocked count.

### GET `/health`
Health check.

---

## Sensitivity levels

| Level | Trigger examples | Destination |
|-------|-----------------|-------------|
| STANDARD | Generic research, coding, summaries | External model (OpenAI) |
| RESTRICTED | PII, GDPR data, customer records | Sovereign cloud |
| SENSITIVE | Contracts, M&A, financial models, NDA | Local / on-premise |
| BLOCKED | API keys, passwords, private keys | Rejected |

---

## Classifier (v1 → v2 roadmap)

**v1 (current):** Rule/keyword based. Deterministic, <1ms, no external calls.  
**v2 (next):** Fine-tuned classifier model (better recall on edge cases, sector-specific patterns).  
**v3 (vision):** Custom classifier per client vertical (legal, finance, healthcare).

Rules are defined in `app/classifier.py` — easy to extend per industry.

---

## Adding a real local model (Ollama)

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull mistral

# Update .env
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_LOCAL_MODEL=mistral
```

Then update `_call_local_mock()` in `router.py` to call Ollama's API.

---

## Project structure

```
governai/
├── app/
│   ├── main.py          # FastAPI server, audit log, stats
│   ├── classifier.py    # Sensitivity classification engine
│   ├── router.py        # Routing logic per destination
│   ├── models.py        # Pydantic schemas
│   └── config.py        # Environment settings
├── demo.py              # Classifier demo (no server needed)
├── run.py               # Entrypoint
├── requirements.txt
└── .env.example
```

---

## YC Demo flow

1. Run `python demo.py` → show 100% accurate classification
2. Start server → send a "review this contract" request → show it routes to local
3. Send "summarize trends" → show it routes to OpenAI
4. Hit `/audit` → show the full decision log
5. Hit `/stats` → show sensitive request rate

**The key message:** GovernAI sits between every employee and every AI model. It knows what's sensitive. It decides. It enforces. In real time.
