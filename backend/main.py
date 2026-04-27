from typing import Any

from fastapi import Body, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from database import init_db
from invoke import invoke_agent
from models import AgentCard, AgentRecord, InvocationRequest, RatingRequest, RatingResponse
from registry import get_rating, rate_agent, register_agent, resolve_agent, search_agents, seed_default_agents


app = FastAPI(
    title="Agentra",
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
    seed_default_agents()


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    return """
    <!doctype html>
    <html lang="en">
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Agentra</title>
        <style>
          :root {
            color-scheme: light;
            --bg: #f4f7fb;
            --panel: #ffffff;
            --ink: #17202a;
            --muted: #637083;
            --line: #d9e0ea;
            --accent: #0f766e;
            --accent-dark: #115e59;
            --soft: #eef6f5;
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
            padding: 40px 0 30px;
          }
          .wrap { width: min(1180px, calc(100% - 32px)); margin: 0 auto; }
          .topline {
            display: flex;
            justify-content: space-between;
            gap: 16px;
            align-items: center;
            flex-wrap: wrap;
          }
          h1 { margin: 0; font-size: clamp(2.6rem, 7vw, 5.8rem); line-height: .95; letter-spacing: 0; }
          .subtitle { margin: 16px 0 0; max-width: 760px; color: #d6e6e3; font-size: clamp(1.05rem, 2vw, 1.35rem); line-height: 1.55; }
          .hero-actions { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 22px; }
          .examples { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 22px; }
          .chip {
            border: 1px solid rgba(255,255,255,.22);
            background: rgba(255,255,255,.1);
            color: #effffb;
            border-radius: 999px;
            padding: 8px 12px;
            font-weight: 750;
            font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace;
          }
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
          .section-title { margin: 10px 0 14px; font-size: 1.35rem; }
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
          .span-12 { grid-column: 1 / -1; }
          h2 { margin: 0 0 14px; font-size: 1.05rem; }
          p { line-height: 1.6; }
          .help { margin: 6px 0 0; color: var(--muted); font-size: .83rem; }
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
          .agents {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 12px;
          }
          .agent-tile {
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 14px;
            background: #fbfcfe;
            min-height: 144px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
          }
          .agent-name {
            font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace;
            font-weight: 800;
            color: var(--accent-dark);
            word-break: break-word;
          }
          .agent-desc { margin: 8px 0 12px; color: var(--muted); font-size: .9rem; }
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
          header button, header a.button { background: #f7fffd; color: #0f3f3b; }
          button.secondary, a.button.secondary {
            background: #eef4f3;
            color: var(--accent-dark);
            border: 1px solid #bfd8d4;
          }
          button:hover, a.button:hover { filter: brightness(.96); }
          .output-card { position: static; }
          .response-card {
            align-self: stretch;
          }
          .calling {
            display: inline-flex;
            gap: 8px;
            align-items: center;
            margin: -2px 0 12px;
            padding: 7px 10px;
            background: var(--soft);
            border: 1px solid #c8dfdb;
            border-radius: 999px;
            color: var(--accent-dark);
            font-size: .86rem;
          }
          pre {
            min-height: 210px;
            max-height: 520px;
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
          #output {
            min-height: 275px;
          }
          .curl { min-height: 0; background: #0b1220; color: #dbeafe; }
          .steps {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 14px;
          }
          .step {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 8px;
            min-height: 150px;
            padding: 18px;
          }
          .step-head {
            display: flex;
            align-items: center;
            gap: 9px;
            margin-bottom: 14px;
          }
          .step-num {
            width: 30px;
            height: 30px;
            border-radius: 999px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background: var(--accent);
            color: white;
            flex: 0 0 30px;
            font-weight: 800;
          }
          .step p {
            margin: 0;
            color: var(--ink);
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
            .span-7, .span-5, .span-6, .span-12 { grid-column: 1 / -1; }
            .row { grid-template-columns: 1fr; }
            .agents, .steps { grid-template-columns: 1fr; }
          }
        </style>
      </head>
      <body>
        <header>
          <div class="wrap">
            <div class="topline">
              <div>
                <h1>Agentra</h1>
                <p class="subtitle"><strong>DNS for AI Agents.</strong> Register, discover, and call AI agents by name.</p>
                <div class="examples" aria-label="Agent name examples">
                  <span class="chip">resume.agent</span>
                  <span class="chip">finance.agent</span>
                  <span class="chip">email.agent</span>
                </div>
                <div class="hero-actions">
                  <button id="tryDemoBtn">Try instantly</button>
                  <a class="button secondary" href="#usage">View API Usage</a>
                </div>
              </div>
              <div class="status"><span id="statusDot" class="dot"></span><span id="statusText">Checking API</span></div>
            </div>
          </div>
        </header>
        <main class="wrap">
          <div class="grid">
            <section class="card span-12">
              <div class="method">Pre-registered</div>
              <h2 class="section-title">Available Agents</h2>
              <div class="agents" id="availableAgents"></div>
            </section>

            <section class="card span-7">
              <div class="method">POST /register</div>
              <h2>Register Agent</h2>
              <div class="row">
                <div>
                  <label for="agentName">Name</label>
                  <input id="agentName" value="finance.agent" placeholder="finance.agent" autocomplete="off">
                  <p class="help">Unique agent name (like a domain). Example: finance.agent</p>
                </div>
                <div>
                  <label for="skills">Skills</label>
                  <input id="skills" value="finance,research" placeholder="finance,research" autocomplete="off">
                </div>
              </div>
              <label for="endpoint">Endpoint</label>
              <input id="endpoint" value="https://postman-echo.com/post" placeholder="https://api.example.com/agent" autocomplete="off">
              <label for="description">Description</label>
              <textarea id="description" placeholder="What does this agent do?">Analyzes markets and answers finance questions</textarea>
              <div class="actions">
                <button id="registerBtn">Register</button>
                <button id="resolveBtn" class="secondary">Resolve</button>
              </div>
            </section>

            <section class="card span-5">
              <div class="method">GET /search</div>
              <h2>Discover Agents</h2>
              <div>
                <label for="skill">Skill</label>
                <input id="skill" value="resume" placeholder="resume" autocomplete="off">
                <label for="query">Text Query</label>
                <input id="query" placeholder="optional: agent name or description" autocomplete="off">
              </div>
              <div class="actions">
                <button id="searchBtn">Search</button>
                <a class="button secondary" href="#usage">View API Usage</a>
              </div>
            </section>

            <section class="card span-6">
              <div class="method">POST /invoke</div>
              <h2>Call Agent</h2>
              <div class="calling">Calling: <strong id="callingName">resume.agent</strong></div>
              <label for="invokeName">Agent Name</label>
              <input id="invokeName" value="resume.agent" placeholder="resume.agent" autocomplete="off">
              <label for="payload">Input JSON or text</label>
              <textarea id="payload" placeholder='{"text":"Build my resume"}'>{"text":"Build my resume"}</textarea>
              <div class="actions">
                <button id="invokeBtn">Call Agent</button>
              </div>
            </section>

            <section class="card span-6 output-card response-card" id="responsePanel">
              <div class="method">Response</div>
              <h2 id="outputTitle">Response from resume.agent</h2>
              <pre id="output">Click Try Demo or call an agent to see structured output.</pre>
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

            <section class="card span-6" id="usage">
              <div class="method">API Usage</div>
              <h2>Call by agent name</h2>
              <pre class="curl">curl -X POST https://agenthub-production-442e.up.railway.app/invoke/resume.agent \\
  -H "Content-Type: application/json" \\
  -d '{"text":"hello"}'</pre>
            </section>

            <section class="span-6">
              <h2 class="section-title">How it works</h2>
              <div class="steps">
                <div class="step"><div class="step-head"><span class="step-num">1</span><strong>Register</strong></div><p>Register your agent with a unique name.</p></div>
                <div class="step"><div class="step-head"><span class="step-num">2</span><strong>Discover</strong></div><p>Others can resolve it or search by skill.</p></div>
                <div class="step"><div class="step-head"><span class="step-num">3</span><strong>Invoke</strong></div><p>Anyone can call it through the registry API.</p></div>
              </div>
            </section>
          </div>
        </main>
        <script>
          const $ = (id) => document.getElementById(id);
          const output = $("output");
          const defaultAgents = [
            {name: "resume.agent", description: "Builds resumes", payload: {"text":"Build my resume"}},
            {name: "email.agent", description: "Sends emails", payload: {"text":"Write a follow-up email"}},
            {name: "summarizer.agent", description: "Summarizes text", payload: {"text":"Summarize this meeting transcript"}},
            {name: "scraper.agent", description: "Scrapes websites", payload: {"text":"Scrape example.com"}},
            {name: "jobsearch.agent", description: "Finds jobs", payload: {"text":"Find AI engineering jobs"}}
          ];
          const out = (value, failed = false) => {
            output.className = failed ? "error" : "";
            const agentName = $("invokeName").value || $("agentName").value || "agent";
            $("outputTitle").textContent = `Response from ${agentName}`;
            if (value === undefined || value === null || value === "" || (typeof value === "object" && Object.keys(value).length === 0)) {
              output.textContent = "Agent responded but no structured output";
              $("responsePanel").scrollIntoView({behavior: "smooth", block: "nearest"});
              return;
            }
            output.textContent = typeof value === "string" ? value : JSON.stringify(value, null, 2);
            $("responsePanel").scrollIntoView({behavior: "smooth", block: "nearest"});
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
          function setInvokeAgent(name, payload) {
            $("invokeName").value = name;
            $("ratingName").value = name;
            $("callingName").textContent = name;
            if (payload) $("payload").value = JSON.stringify(payload);
          }
          function renderAgents() {
            $("availableAgents").innerHTML = defaultAgents.map(agent => `
              <div class="agent-tile">
                <div>
                  <div class="agent-name">${agent.name}</div>
                  <p class="agent-desc">${agent.description}</p>
                </div>
                <button class="secondary use-agent" data-agent="${agent.name}">Use</button>
              </div>
            `).join("");
            document.querySelectorAll(".use-agent").forEach(button => {
              button.addEventListener("click", () => {
                const agent = defaultAgents.find(item => item.name === button.dataset.agent);
                setInvokeAgent(agent.name, agent.payload);
              });
            });
          }
          async function checkHealth() {
            try {
              const response = await fetch("/health");
              if (!response.ok) throw new Error("health failed");
              $("statusDot").classList.add("ok");
              $("statusText").textContent = "API online";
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
            $("callingName").textContent = $("invokeName").value;
            await api(`/invoke/${encodeURIComponent($("invokeName").value)}`, {method:"POST", body: JSON.stringify(body)});
          }
          async function tryDemo() {
            setInvokeAgent("resume.agent", {"text":"Build my resume"});
            await invoke();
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
          $("tryDemoBtn").addEventListener("click", tryDemo);
          $("invokeName").addEventListener("input", () => $("callingName").textContent = $("invokeName").value || "agent");
          renderAgents();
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
async def invoke(name: str, request: Any = Body(...)):
    payload = request["input"] if isinstance(request, dict) and "input" in request else request
    return invoke_agent(name, InvocationRequest(input=payload))


@app.post("/rate/{name}", response_model=RatingResponse)
async def rate(name: str, request: RatingRequest):
    return rate_agent(name, request.score)


@app.get("/rating/{name}", response_model=RatingResponse)
async def rating(name: str):
    return get_rating(name)
