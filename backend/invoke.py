import requests
from fastapi import HTTPException

from models import InvocationRequest
from registry import resolve_agent


def invoke_agent(name: str, request: InvocationRequest):
    agent = resolve_agent(name)
    try:
        response = requests.post(str(agent.endpoint), json=request.model_dump(), timeout=15)
        response.raise_for_status()
    except requests.Timeout as exc:
        raise HTTPException(status_code=504, detail=f"agent '{agent.name}' timed out") from exc
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"agent '{agent.name}' invocation failed: {exc}") from exc

    try:
        return response.json()
    except ValueError:
        return {"result": response.text}
