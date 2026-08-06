# Multi-Agent AI Customer Support System

An automated customer support system where specialized AI agents collaborate
to understand queries, retrieve knowledge, generate tickets, and craft
responses — orchestrated with LangGraph and (as an alternative pattern)
CrewAI, served via FastAPI.

## Architecture

Four specialized agents run in a pipeline for every incoming customer message:

```
Customer Message
      │
      ▼
┌─────────────────────────┐
│ 1. Query Understanding   │  → classifies intent + urgency, extracts entities
└─────────────────────────┘
      │
      ▼
┌─────────────────────────┐
│ 2. Knowledge Retrieval    │  → pulls relevant KB snippets + account details
└─────────────────────────┘
      │
      ▼
┌─────────────────────────┐
│ 3. Ticket Generation       │  → decides if a human ticket is needed + priority
└─────────────────────────┘
      │
      ▼
┌─────────────────────────┐
│ 4. Response Creation        │  → writes the final grounded customer reply
└─────────────────────────┘
      │
      ▼
  Final Response + Ticket (if any)
```

- **LangGraph** (`app/orchestrator.py`) drives the production request path as
  an explicit state graph — deterministic, inspectable, easy to extend with
  conditional branches.
- **CrewAI** (`app/crew.py`) shows the same four agents expressed as
  role-based collaborators, useful for more open-ended delegation scenarios.
- Every agent reads/writes a shared `SupportState` object, so the full
  reasoning trace (`agent_trace`) is visible in every API response.

## Tech Stack

Python · LangGraph · CrewAI · OpenAI API · FastAPI · REST APIs

## Getting Started

### 1. Configure

```bash
git clone https://github.com/<your-username>/multi-agent-support-system.git
cd multi-agent-support-system
cp .env.example .env
# add your OPENAI_API_KEY
```

### 2. Run locally

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Docs at `http://localhost:8001/docs`.

### 3. Run with Docker

```bash
docker compose up --build
```

## API Usage

**Submit a support query**
```bash
curl -X POST http://localhost:8001/support/query \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST-1002",
    "message": "I was charged twice this month and my dashboard wont load."
  }'
```

Example response:
```json
{
  "customer_id": "CUST-1002",
  "intent": "billing",
  "urgency": "high",
  "entities": {},
  "ticket_id": "TCK-9F3A21B4",
  "ticket_priority": "high",
  "needs_ticket": true,
  "response": "Hi Priya, I'm sorry about the double charge and dashboard issue...",
  "knowledge_sources": ["billing_faq", "technical_faq"],
  "agent_trace": ["query_understanding", "knowledge_retrieval", "ticket_generation", "response_creation"]
}
```

**Health check**
```bash
curl http://localhost:8001/health
```

**Run the CrewAI variant standalone**
```bash
python -m app.crew
```

## External Integrations

- `app/integrations/accounts_client.py` — customer account lookups (mocked
  here; swap in a real HTTP call to your CRM/billing system).
- `app/integrations/knowledge_base.py` — support knowledge base search
  (simple keyword match here; swap in a real vector store — see the
  companion RAG project — for production semantic search).

## Testing

```bash
pytest
```

## Project Structure

```
multi-agent-support-system/
├── app/
│   ├── main.py                    # FastAPI app & routes
│   ├── config.py                   # Settings
│   ├── state.py                     # Shared LangGraph state schema
│   ├── orchestrator.py               # LangGraph workflow definition
│   ├── crew.py                        # CrewAI alternative orchestration
│   ├── schemas.py                      # Pydantic request/response models
│   ├── agents/
│   │   ├── query_understanding.py
│   │   ├── knowledge_retrieval.py
│   │   ├── ticket_generation.py
│   │   └── response_creation.py
│   └── integrations/
│       ├── accounts_client.py
│       └── knowledge_base.py
├── tests/
│   ├── test_api.py
│   └── test_agents.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## License

MIT
