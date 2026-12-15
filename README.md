# GovernAI

Control layer for enterprise AI usage.

**[▶ Live demo](https://azilizineb-wq.github.io/governai/)**: the classifier runs in your browser, nothing is sent anywhere.

![GovernAI dashboard](apercu.png)

---

Companies are already using AI across workflows.
Contracts, financial data, and customer information are being sent to external models — without control.

This creates immediate risks: data leakage, compliance exposure, and uncontrolled costs.

---

GovernAI sits between users and AI models.

Every request is:

* inspected
* classified
* routed

in real time.

No change in user behavior.
Just a proxy.

---

## How it works

```
Employee → GovernAI → classify → route → AI model
                         ↓
              STANDARD   → External (OpenAI)
              RESTRICTED → Sovereign cloud (EU)
              SENSITIVE  → Local / on-premise
              BLOCKED    → Rejected
```

---

## Demo

```bash
pip install -r requirements.txt
python run.py
```

Open http://localhost:8000 for the dashboard. Copy `.env.example` to `.env` to add your OpenAI key, a local model or a sovereign cloud endpoint.

Without any key, the proxy still classifies and routes every request: BLOCKED requests are rejected and never leave GovernAI, and RESTRICTED requests are held until a sovereign endpoint is configured (they never fall back to an external model).

---

## API

### POST `/v1/chat/completions`

Drop-in replacement for OpenAI.

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Review this contract..."}]
  }'
```

Response:

```json
{
  "choices": [...],
  "governai_metadata": {
    "destination": "local",
    "sensitivity": "SENSITIVE"
  }
}
```

---

## Endpoints

* `/audit` → last routing decisions
* `/stats` → aggregated metrics
* `/health` → service status

---

## Sensitivity levels

| Level      | Example use case        | Routing        |
| ---------- | ----------------------- | -------------- |
| STANDARD   | Generic queries         | External model |
| RESTRICTED | PII, customer data      | EU cloud       |
| SENSITIVE  | Contracts, finance, M&A | Local model    |
| BLOCKED    | Secrets, API keys       | Rejected       |

---

## Classifier

Current version is rule-based (deterministic, fast, no external calls).

Planned evolution:

* v2 → fine-tuned classifier
* v3 → industry-specific models

Rules defined in `app/classifier.py`.

---

## Local model (optional)

```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull mistral
```

Then configure:

```
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_LOCAL_MODEL=mistral
```

---

## Project structure

```
governai/
├── app/
│   ├── main.py
│   ├── classifier.py
│   ├── router.py
│   ├── models.py
│   └── config.py
├── index.html     # dashboard (live demo on GitHub Pages)
├── demo.py
├── run.py
├── requirements.txt
└── .env.example
```

---

## Demo flow

1. Run `python demo.py`
2. Send a sensitive prompt → routed to local
3. Send a generic prompt → routed externally
4. Check `/audit` and `/stats`

GovernAI inspects and enforces every request in real time.

---

## Status

Functional MVP: classifier (12/12 on the demo set), routing, audit log and metrics.

Next: fine-tuned classifier, authentication and per-team policies, persistent audit log.
