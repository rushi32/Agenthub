import requests
from fastapi import HTTPException

from models import InvocationRequest
from registry import resolve_agent


def _demo_response(name: str, payload):
    if isinstance(payload, dict):
        text = payload.get("text") or payload.get("message") or payload
    else:
        text = payload
    responses = {
        "resume.agent": {
            "result": "Resume draft generated",
            "agent": "resume.agent",
            "summary": "Created a concise resume outline with headline, experience bullets, and skills.",
            "input": text,
        },
        "email.agent": {
            "result": "Email draft generated",
            "agent": "email.agent",
            "subject": "Following up",
            "body": "Hi, here is a polished email draft based on your request.",
            "input": text,
        },
        "summarizer.agent": {
            "result": "Summary generated",
            "agent": "summarizer.agent",
            "summary": "Key points extracted and condensed into a short summary.",
            "input": text,
        },
        "scraper.agent": {
            "result": "Scrape plan generated",
            "agent": "scraper.agent",
            "items": ["page title", "main links", "primary content"],
            "input": text,
        },
        "jobsearch.agent": {
            "result": "Job search generated",
            "agent": "jobsearch.agent",
            "matches": ["AI Engineer", "Backend Engineer", "Product Engineer"],
            "input": text,
        },
    }
    return responses.get(name)


def invoke_agent(name: str, request: InvocationRequest):
    agent = resolve_agent(name)
    response = _demo_response(agent.name, request.input)
    if response:
        return response

    try:
        response = requests.post(str(agent.endpoint), json=request.model_dump(), timeout=15)
        response.raise_for_status()
    except requests.Timeout as exc:
        raise HTTPException(status_code=504, detail=f"agent '{agent.name}' timed out") from exc
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"agent '{agent.name}' invocation failed: {exc}") from exc

    try:
        parsed = response.json()
        return parsed if parsed not in ({}, None, "") else {"result": "Agent responded but no structured output"}
    except ValueError:
        return {"result": response.text or "Agent responded but no structured output"}
