from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from database import init_db
from invoke import invoke_agent
from models import AgentCard, AgentRecord, InvocationRequest, RatingRequest, RatingResponse
from registry import get_rating, rate_agent, register_agent, resolve_agent, search_agents


app = FastAPI(
    title="AgentHub",
    description="A registry, discovery, and invocation layer for AI agents.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup() -> None:
    init_db()


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    return """
    <!doctype html>
    <html>
      <head>
        <title>AgentHub</title>
        <style>
          body { font-family: Arial, sans-serif; margin: 2rem; max-width: 900px; }
          input, textarea, button { display: block; width: 100%; margin: .45rem 0; padding: .65rem; }
          button { width: auto; cursor: pointer; }
          section { border-top: 1px solid #ddd; padding: 1rem 0; }
          pre { background: #111; color: #f4f4f4; padding: 1rem; overflow: auto; }
        </style>
      </head>
      <body>
        <h1>AgentHub</h1>
        <section>
          <h2>Register</h2>
          <input id="name" value="resume.agent" placeholder="name">
          <textarea id="description">Processes resume-related input</textarea>
          <input id="endpoint" value="http://127.0.0.1:9001/" placeholder="endpoint">
          <input id="skills" value="resume,parser" placeholder="skills comma-separated">
          <button onclick="register()">Register agent</button>
        </section>
        <section>
          <h2>Search</h2>
          <input id="skill" value="resume" placeholder="skill">
          <button onclick="search()">Search</button>
        </section>
        <section>
          <h2>Invoke</h2>
          <input id="invokeName" value="resume.agent" placeholder="agent name">
          <textarea id="payload">hello from AgentHub</textarea>
          <button onclick="invoke()">Call agent</button>
        </section>
        <pre id="output"></pre>
        <script>
          const out = (value) => output.textContent = JSON.stringify(value, null, 2);
          async function register() {
            const body = {
              name: name.value,
              description: description.value,
              endpoint: endpoint.value,
              skills: skills.value.split(",").map(s => s.trim()).filter(Boolean)
            };
            out(await (await fetch("/register", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify(body)})).json());
          }
          async function search() {
            out(await (await fetch(`/search?skill=${encodeURIComponent(skill.value)}`)).json());
          }
          async function invoke() {
            const body = {input: payload.value};
            out(await (await fetch(`/invoke/${encodeURIComponent(invokeName.value)}`, {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify(body)})).json());
          }
        </script>
      </body>
    </html>
    """


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/register", response_model=AgentRecord)
async def register(card: AgentCard) -> AgentRecord:
    return register_agent(card)


@app.get("/resolve/{name}", response_model=AgentRecord)
async def resolve(name: str) -> AgentRecord:
    return resolve_agent(name)


@app.get("/search", response_model=list[AgentRecord])
async def search(skill: str | None = None, q: str | None = None) -> list[AgentRecord]:
    return search_agents(skill=skill, q=q)


@app.post("/invoke/{name}")
async def invoke(name: str, request: InvocationRequest):
    return invoke_agent(name, request)


@app.post("/rate/{name}", response_model=RatingResponse)
async def rate(name: str, request: RatingRequest):
    return rate_agent(name, request.score)


@app.get("/rating/{name}", response_model=RatingResponse)
async def rating(name: str):
    return get_rating(name)
