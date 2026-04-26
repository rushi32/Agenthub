import json
import sqlite3

from fastapi import HTTPException

from database import execute, get_connection
from models import AgentCard, AgentRecord


DEFAULT_AGENTS = [
    {
        "name": "resume.agent",
        "description": "Builds resumes",
        "endpoint": "http://agenthub.local/demo/resume.agent",
        "skills": ["resume", "career", "document"],
    },
    {
        "name": "email.agent",
        "description": "Sends emails",
        "endpoint": "http://agenthub.local/demo/email.agent",
        "skills": ["email", "communication"],
    },
    {
        "name": "summarizer.agent",
        "description": "Summarizes text",
        "endpoint": "http://agenthub.local/demo/summarizer.agent",
        "skills": ["summary", "writing"],
    },
    {
        "name": "scraper.agent",
        "description": "Scrapes websites",
        "endpoint": "http://agenthub.local/demo/scraper.agent",
        "skills": ["scrape", "web"],
    },
    {
        "name": "jobsearch.agent",
        "description": "Finds jobs",
        "endpoint": "http://agenthub.local/demo/jobsearch.agent",
        "skills": ["jobs", "career"],
    },
]


def _rating_for(name: str) -> tuple[float | None, int]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT AVG(score) AS average_rating, COUNT(*) AS rating_count FROM ratings WHERE agent_name = ?",
            (name,),
        ).fetchone()
    count = int(row["rating_count"] or 0)
    average = round(float(row["average_rating"]), 2) if row["average_rating"] is not None else None
    return average, count


def _row_to_agent(row) -> AgentRecord:
    average, count = _rating_for(row["name"])
    return AgentRecord(
        name=row["name"],
        description=row["description"],
        endpoint=row["endpoint"],
        skills=json.loads(row["skills"]),
        average_rating=average,
        rating_count=count,
    )


def register_agent(card: AgentCard) -> AgentRecord:
    try:
        execute(
            """
            INSERT INTO agents (name, description, endpoint, skills, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(name) DO UPDATE SET
                description = excluded.description,
                endpoint = excluded.endpoint,
                skills = excluded.skills,
                updated_at = CURRENT_TIMESTAMP
            """,
            (card.name, card.description, str(card.endpoint), json.dumps(card.skills)),
        )
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail=f"registry write failed: {exc}") from exc
    return resolve_agent(card.name)


def seed_default_agents() -> None:
    for agent in DEFAULT_AGENTS:
        register_agent(AgentCard(**agent))


def resolve_agent(name: str) -> AgentRecord:
    normalized = name.strip().lower()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM agents WHERE name = ?", (normalized,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"agent '{normalized}' not found")
    return _row_to_agent(row)


def search_agents(skill: str | None = None, q: str | None = None) -> list[AgentRecord]:
    skill_filter = skill.strip().lower() if skill else None
    q_filter = q.strip().lower() if q else None

    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM agents ORDER BY name ASC").fetchall()

    agents = [_row_to_agent(row) for row in rows]
    if skill_filter:
        agents = [agent for agent in agents if skill_filter in agent.skills]
    if q_filter:
        agents = [
            agent
            for agent in agents
            if q_filter in agent.name.lower()
            or q_filter in agent.description.lower()
            or any(q_filter in skill for skill in agent.skills)
        ]
    return agents


def rate_agent(name: str, score: int):
    agent = resolve_agent(name)
    execute("INSERT INTO ratings (agent_name, score) VALUES (?, ?)", (agent.name, score))
    average, count = _rating_for(agent.name)
    return {"name": agent.name, "average_rating": average, "rating_count": count}


def get_rating(name: str):
    agent = resolve_agent(name)
    average, count = _rating_for(agent.name)
    return {"name": agent.name, "average_rating": average, "rating_count": count}
