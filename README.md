# AgentHub

AgentHub is a production-ready MVP for an AI agent registry: agents publish an Agent Card, clients discover agents by name or skill, and AgentHub proxies invocations to the selected agent endpoint.

## Structure

```text
agenthub/
+-- backend/
|   +-- main.py
|   +-- models.py
|   +-- registry.py
|   +-- invoke.py
|   +-- database.py
|   +-- requirements.txt
|   +-- railway.toml
|   +-- Dockerfile
+-- sdk/
|   +-- python_sdk.py
+-- agents/
|   +-- sample_agent.py
+-- README.md
```

## Local Setup

```bash
cd agenthub/backend
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

In a second terminal:

```bash
cd agenthub
python agents/sample_agent.py
```

Open the minimal frontend at:

```text
http://127.0.0.1:8000/
```

## API

### Register Agent

```bash
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"name":"resume.agent","description":"Processes resume-related input","endpoint":"http://127.0.0.1:9001/","skills":["resume","parser"]}'
```

### Resolve Agent

```bash
curl http://127.0.0.1:8000/resolve/resume.agent
```

### Search Agents

```bash
curl "http://127.0.0.1:8000/search?skill=resume"
```

### Invoke Agent

```bash
curl -X POST http://127.0.0.1:8000/invoke/resume.agent \
  -H "Content-Type: application/json" \
  -d '{"input":"Parse this resume"}'
```

### Rate Agent

```bash
curl -X POST http://127.0.0.1:8000/rate/resume.agent \
  -H "Content-Type: application/json" \
  -d '{"score":5}'
```

```bash
curl http://127.0.0.1:8000/rating/resume.agent
```

## Python SDK

```python
from sdk.python_sdk import register_agent, resolve_agent, call_agent

register_agent(
    name="resume.agent",
    description="Processes resume-related input",
    endpoint="http://127.0.0.1:9001/",
    skills=["resume", "parser"],
)

print(resolve_agent("resume.agent"))
print(call_agent("resume.agent", "Parse this resume"))
```

## Docker

```bash
cd agenthub/backend
docker build -t agenthub-backend .
docker run --rm -p 8000:8000 agenthub-backend
```

## Railway Deployment

This repository is a small monorepo. The deployable FastAPI service is in `backend/`, so Railway must be configured to build from that subdirectory.

In Railway:

1. Open the AgentHub service.
2. Go to `Settings`.
3. Set `Root Directory` to:

```text
backend
```

4. Redeploy.

Railway will find `backend/Dockerfile` and `backend/railway.toml`. The Docker command binds to Railway's injected `$PORT`, with a local fallback to `8000`.

If you deploy without Docker, use this start command:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```
