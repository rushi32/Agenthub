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
    <html lang="en">
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>AgentHub</title>
        <style>
          :root {
            color-scheme: light;
            --bg: #f6f7fb;
            --panel: #ffffff;
            --ink: #17202a;
            --muted: #637083;
            --line: #d9e0ea;
            --accent: #0f766e;
            --accent-dark: #115e59;
            --danger: #b42318;
            --shadow: 0 18px 45px rgba(17, 24, 39, .08);
          }
          * { box-sizing: border-box; }
          body {
            margin: 0;
            min-height: 100vh;
            background: var(--bg);
            color: var(--ink);
            font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
          }
          header {
            background: #10201f;
            color: white;
            padding: 34px 24px 28px;
          }
          .wrap { width: min(1180px, calc(100% - 32px)); margin: 0 auto; }
          .topline {
            display: flex;
            justify-content: space-between;
            gap: 16px;
            align-items: center;
            flex-wrap: wrap;
          }
          h1 { margin: 0; font-size: clamp(2rem, 5vw, 4rem); line-height: 1; letter-spacing: 0; }
          .subtitle { margin: 12px 0 0; max-width: 760px; color: #c8d8d5; font-size: 1rem; line-height: 1.6; }
          .status {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            border: 1px solid rgba(255,255,255,.18);
            background: rgba(255,255,255,.08);
            padding: 10px 14px;
            font-size: .92rem;
          }
          .dot { width: 9px; height: 9px; border-radius: 999px; background: #f59e0b; display: inline-block; }
          .dot.ok { background: #22c55e; }
          main { padding: 28px 0 44px; }
          .grid {
            display: grid;
            grid-template-columns: repeat(12, 1fr);
            gap: 18px;
            align-items: start;
          }
          .card {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 8px;
            box-shadow: var(--shadow);
            padding: 18px;
          }
          .span-7 { grid-column: span 7; }
          .span-5 { grid-column: span 5; }
          .span-6 { grid-column: span 6; }
          h2 { margin: 0 0 14px; font-size: 1.05rem; }
          label { display: block; margin: 12px 0 6px; color: var(--muted); font-size: .84rem; font-weight: 650; }
          input, textarea {
            width: 100%;
            border: 1px solid var(--line);
            border-radius: 6px;
            color: var(--ink);
            background: #fbfcfe;
            padding: 11px 12px;
            font: inherit;
            outline: none;
          }
          textarea { min-height: 92px; resize: vertical; }
          input:focus, textarea:focus { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(15, 118, 110, .13); }
          .row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
          .actions { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
          button, a.button {
            border: 0;
            border-radius: 6px;
            background: var(--accent);
            color: white;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-height: 40px;
            padding: 0 14px;
            font-weight: 700;
            text-decoration: none;
          }
          button.secondary, a.button.secondary {
            background: #eef4f3;
            color: var(--accent-dark);
            border: 1px solid #bfd8d4;
          }
          button:hover, a.button:hover { filter: brightness(.96); }
          .output-card { position: sticky; top: 18px; }
          pre {
            min-height: 428px;
            max-height: 620px;
            margin: 0;
            overflow: auto;
            background: #111827;
            color: #d1fae5;
            border-radius: 8px;
            padding: 16px;
            font-size: .88rem;
            line-height: 1.55;
            white-space: pre-wrap;
            word-break: break-word;
          }
          .method {
            color: var(--muted);
            font-size: .78rem;
            text-transform: uppercase;
            letter-spacing: .08em;
            margin-bottom: 6px;
          }
          .error { color: var(--danger); }
          @media (max-width: 860px) {
            .span-7, .span-5, .span-6 { grid-column: 1 / -1; }
            .row { grid-template-columns: 1fr; }
            .output-card { position: static; }
          }
        </style>
      </head>
      <body>
        <header>
          <div class="wrap">
            <div class="topline">
              <div>
                <h1>AgentHub</h1>
                <p class="subtitle">Registry, discovery, rating, and invocation for AI agents. Publish an Agent Card, resolve it by name, search by skill, and proxy calls through one directory.</p>
              </div>
              <div class="status"><span id="statusDot" class="dot"></span><span id="statusText">Checking API</span></div>
            </div>
          </div>
        </header>
        <main class="wrap">
          <div class="grid">
            <section class="card span-7">
              <div class="method">POST /register</div>
              <h2>Register Agent</h2>
              <div class="row">
                <div>
                  <label for="agentName">Name</label>
                  <input id="agentName" value="resume.agent" autocomplete="off">
                </div>
                <div>
                  <label for="skills">Skills</label>
                  <input id="skills" value="resume,parser" autocomplete="off">
                </div>
              </div>
              <label for="endpoint">Endpoint</label>
              <input id="endpoint" value="https://postman-echo.com/post" autocomplete="off">
              <label for="description">Description</label>
              <textarea id="description">Processes resume-related input</textarea>
              <div class="actions">
                <button id="registerBtn">Register</button>
                <button id="resolveBtn" class="secondary">Resolve</button>
              </div>
            </section>

            <section class="card span-5 output-card">
              <div class="method">Response</div>
              <h2>API Output</h2>
              <pre id="output">Ready.</pre>
            </section>

            <section class="card span-6">
              <div class="method">GET /search</div>
              <h2>Discover Agents</h2>
              <div class="row">
                <div>
                  <label for="skill">Skill</label>
                  <input id="skill" value="resume" autocomplete="off">
                </div>
                <div>
                  <label for="query">Text Query</label>
                  <input id="query" placeholder="optional" autocomplete="off">
                </div>
              </div>
              <div class="actions">
                <button id="searchBtn">Search</button>
                <a class="button secondary" href="/docs">Open API Docs</a>
              </div>
            </section>

            <section class="card span-6">
              <div class="method">POST /invoke</div>
              <h2>Invoke Agent</h2>
              <label for="invokeName">Agent Name</label>
              <input id="invokeName" value="resume.agent" autocomplete="off">
              <label for="payload">Input JSON or text</label>
              <textarea id="payload">{"message":"hello from AgentHub"}</textarea>
              <div class="actions">
                <button id="invokeBtn">Invoke</button>
              </div>
            </section>

            <section class="card span-6">
              <div class="method">POST /rate</div>
              <h2>Rate Agent</h2>
              <div class="row">
                <div>
                  <label for="ratingName">Agent Name</label>
                  <input id="ratingName" value="resume.agent" autocomplete="off">
                </div>
                <div>
                  <label for="score">Score</label>
                  <input id="score" type="number" min="1" max="5" value="5">
                </div>
              </div>
              <div class="actions">
                <button id="rateBtn">Submit Rating</button>
                <button id="getRatingBtn" class="secondary">Get Rating</button>
              </div>
            </section>
          </div>
        </main>
        <script>
          const $ = (id) => document.getElementById(id);
          const output = $("output");
          const out = (value, failed = false) => {
            output.className = failed ? "error" : "";
            output.textContent = typeof value === "string" ? value : JSON.stringify(value, null, 2);
          };
          async function api(path, options = {}) {
            const response = await fetch(path, {
              headers: {"content-type": "application/json"},
              ...options
            });
            const text = await response.text();
            let body;
            try { body = text ? JSON.parse(text) : {}; } catch { body = text; }
            if (!response.ok) {
              out({status: response.status, error: body}, true);
              throw new Error(`Request failed with ${response.status}`);
            }
            out(body);
            return body;
          }
          function parseInput(value) {
            try { return JSON.parse(value); } catch { return value; }
          }
          async function checkHealth() {
            try {
              await api("/health");
              $("statusDot").classList.add("ok");
              $("statusText").textContent = "API online";
              out("Ready.");
            } catch {
              $("statusText").textContent = "API unavailable";
            }
          }
          async function register() {
            const body = {
              name: $("agentName").value,
              description: $("description").value,
              endpoint: $("endpoint").value,
              skills: $("skills").value.split(",").map(s => s.trim()).filter(Boolean)
            };
            $("invokeName").value = body.name;
            $("ratingName").value = body.name;
            await api("/register", {method:"POST", body: JSON.stringify(body)});
          }
          async function resolve() {
            await api(`/resolve/${encodeURIComponent($("agentName").value)}`);
          }
          async function search() {
            const params = new URLSearchParams();
            if ($("skill").value.trim()) params.set("skill", $("skill").value.trim());
            if ($("query").value.trim()) params.set("q", $("query").value.trim());
            await api(`/search?${params.toString()}`);
          }
          async function invoke() {
            const body = {input: parseInput($("payload").value)};
            await api(`/invoke/${encodeURIComponent($("invokeName").value)}`, {method:"POST", body: JSON.stringify(body)});
          }
          async function rate() {
            await api(`/rate/${encodeURIComponent($("ratingName").value)}`, {
              method:"POST",
              body: JSON.stringify({score: Number($("score").value)})
            });
          }
          async function getRating() {
            await api(`/rating/${encodeURIComponent($("ratingName").value)}`);
          }
          $("registerBtn").addEventListener("click", register);
          $("resolveBtn").addEventListener("click", resolve);
          $("searchBtn").addEventListener("click", search);
          $("invokeBtn").addEventListener("click", invoke);
          $("rateBtn").addEventListener("click", rate);
          $("getRatingBtn").addEventListener("click", getRating);
          checkHealth();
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
