from typing import Any

import requests


class AgentHubClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000") -> None:
        self.base_url = base_url.rstrip("/")

    def register_agent(self, name: str, description: str, endpoint: str, skills: list[str]) -> dict[str, Any]:
        response = requests.post(
            f"{self.base_url}/register",
            json={"name": name, "description": description, "endpoint": endpoint, "skills": skills},
            timeout=15,
        )
        response.raise_for_status()
        return response.json()

    def resolve_agent(self, name: str) -> dict[str, Any]:
        response = requests.get(f"{self.base_url}/resolve/{name}", timeout=15)
        response.raise_for_status()
        return response.json()

    def call_agent(self, name: str, payload: Any) -> dict[str, Any]:
        response = requests.post(f"{self.base_url}/invoke/{name}", json={"input": payload}, timeout=30)
        response.raise_for_status()
        return response.json()


def register_agent(
    name: str,
    description: str,
    endpoint: str,
    skills: list[str],
    base_url: str = "http://127.0.0.1:8000",
) -> dict[str, Any]:
    return AgentHubClient(base_url).register_agent(name, description, endpoint, skills)


def resolve_agent(name: str, base_url: str = "http://127.0.0.1:8000") -> dict[str, Any]:
    return AgentHubClient(base_url).resolve_agent(name)


def call_agent(name: str, payload: Any, base_url: str = "http://127.0.0.1:8000") -> dict[str, Any]:
    return AgentHubClient(base_url).call_agent(name, payload)
