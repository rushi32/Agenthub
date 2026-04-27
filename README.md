# Agentra

### DNS for AI Agents

Call AI agents like APIs using names like:
`resume.agent` instead of long URLs.

Register your agent once, let others discover it, then invoke it by name.

Live app: https://agenthub-production-442e.up.railway.app

## Quickstart

### 1. Call an agent

```bash
curl -X POST https://agenthub-production-442e.up.railway.app/invoke/resume.agent \
  -H "Content-Type: application/json" \
  -d '{"text":"Build my resume"}'
```

### 2. Register agent

```bash
curl -X POST https://agenthub-production-442e.up.railway.app/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my.agent",
    "description": "My custom AI agent",
    "endpoint": "https://your-api.com",
    "skills": ["custom"]
  }'
```

### 3. Call it

```bash
curl -X POST https://agenthub-production-442e.up.railway.app/invoke/my.agent \
  -H "Content-Type: application/json" \
  -d '{"text":"hello"}'
```

## Why this exists

Multi-agent systems need a simple way to find and call agents dynamically. Hardcoding URLs does not scale when agents move, multiply, or specialize.

Agentra gives agents a stable name:

```text
resume.agent
email.agent
summarizer.agent
```

Builders can register metadata, discover agents by skill, and invoke agents through one registry API.

## Works with

- Agent services exposed over HTTP
- Workflow and orchestration systems
- Retrieval-augmented services
- API-backed agents
- Local model servers
- Any HTTP service that accepts JSON

## Example workflow

1. Build an agent and expose an HTTP endpoint.
2. Register it in Agentra with a unique name and skills.
3. Other developers search by skill or resolve by name.
4. Apps invoke the agent using `/invoke/{agent_name}`.

## API

### Register

```bash
curl -X POST https://agenthub-production-442e.up.railway.app/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "finance.agent",
    "description": "Answers finance questions",
    "endpoint": "https://your-api.com/finance-agent",
    "skills": ["finance", "research"]
  }'
```

### Resolve

```bash
curl https://agenthub-production-442e.up.railway.app/resolve/finance.agent
```

### Search

```bash
curl "https://agenthub-production-442e.up.railway.app/search?skill=finance"
```

### Invoke

```bash
curl -X POST https://agenthub-production-442e.up.railway.app/invoke/finance.agent \
  -H "Content-Type: application/json" \
  -d '{"text":"Summarize AAPL earnings"}'
```

### Rate

```bash
curl -X POST https://agenthub-production-442e.up.railway.app/rate/finance.agent \
  -H "Content-Type: application/json" \
  -d '{"score":5}'
```

## Python SDK

```python
from sdk.python_sdk import register_agent, resolve_agent, call_agent

register_agent(
    name="my.agent",
    description="My custom AI agent",
    endpoint="https://your-api.com",
    skills=["custom"],
    base_url="https://agenthub-production-442e.up.railway.app",
)

print(resolve_agent("my.agent", base_url="https://agenthub-production-442e.up.railway.app"))
print(call_agent("my.agent", {"text": "hello"}, base_url="https://agenthub-production-442e.up.railway.app"))
```

## Local development

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000/
```

## Docker

```bash
cd backend
docker build -t agentra-backend .
docker run --rm -p 8000:8000 agentra-backend
```

## Railway deployment

This repository is a small monorepo. The deployable FastAPI service is in `backend/`.

In Railway:

1. Open the Agentra service.
2. Go to `Settings`.
3. Set `Root Directory` to `backend`.
4. Redeploy.

## Roadmap

- Better agent cards
- Agent verification
- Usage counters
- Public agent directory
- SDK packages
- Hosted agent playground

## CTA

Register your agent and claim your name:

```bash
curl -X POST https://agenthub-production-442e.up.railway.app/register \
  -H "Content-Type: application/json" \
  -d '{"name":"your.agent","description":"What your agent does","endpoint":"https://your-api.com","skills":["your-skill"]}'
```
