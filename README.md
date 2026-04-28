# Python AI Letta Agent Template (`python_ai_letta_template`)

A Copier template for bootstrapping production-ready AI agent projects using [Letta](https://github.com/letta-ai/letta) (formerly MemGPT), with Anthropic / Bedrock / OpenAI provider support, a Streamlit chat UI, and a modern Python toolchain: `uv`, `ruff`, tests, docs, Docker, and releases.

## Why this template
- Start fast with a **persistent, memory-managing agent** architecture — Letta's headline feature.
- Includes working examples of `client.tools.upsert_from_function`, `client.agents.create`, memory blocks, and message routing.
- Streamlit chat UI with session management ready to go.
- Provider-agnostic — flip `LLM_PROVIDER` between Anthropic API, AWS Bedrock, and OpenAI (configured server-side).
- Keep quality automated with linting, formatting, type checking, and tests.

## ⚠️ Letta requires a running server

Unlike the other framework templates, Letta is **client/server**. You need a Letta server reachable from your project. The Makefile includes shortcuts:

```bash
make letta-up      # docker run letta/letta:latest on :8283
make letta-down    # stop and remove the container
```

Default `LETTA_BASE_URL` is `http://localhost:8283`. The server reads its own provider credentials (e.g., `ANTHROPIC_API_KEY`) — the env var is forwarded into the docker container by `make letta-up`.

## Technology stack
- [Letta](https://github.com/letta-ai/letta) for stateful, persistent agents with managed memory blocks.
- [`letta-client`](https://pypi.org/project/letta-client/) — the Python client SDK.
- [Streamlit](https://streamlit.io/) for the web chat UI.
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) for typed configuration.
- [Copier](https://copier.readthedocs.io/), [uv](https://docs.astral.sh/uv/), [ruff](https://docs.astral.sh/ruff/), `pre-commit`, `pytest`, [MkDocs](https://www.mkdocs.org/) Material, [Docker](https://www.docker.com/).
- `AGENTS.md.jinja` to generate a project-specific `AGENTS.md`.

## Usage

```bash
uvx copier copy Template/python_ai_letta_template my_first_agent \
  --data package_name=my_first_agent \
  --data project_description="My first agent" \
  --data github_username=YOU
```

## Quick start

### 1. Install [`uv`](https://github.com/astral-sh/uv) and Docker

### 2. Create the project using copier

```bash
uvx copier copy <path-to>/python_ai_letta_template my-letta-agent
```

| Prompt | Description |
|--------|-------------|
| `package_name` | Name of the Python AI agent package |
| `project_description` | Short description of the project |
| `github_username` | GitHub username or organization name |

### 3. Setup

```bash
cd my-letta-agent
git init --initial-branch=main
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY, LETTA_BASE_URL, optionally LETTA_TOKEN
make install
git add . && git commit -m "feat: first commit"
```

### 4. Start the Letta server, then run the agent

```bash
make letta-up    # starts the Letta server in Docker on :8283
make run         # CLI: creates an agent, sends the default query
make repl        # CLI: interactive REPL
make ui          # Streamlit UI
```

When you're done:

```bash
make letta-down
```

## Generated project structure

```
your-project/
├── app.py
├── main.py
├── pyproject.toml
├── Makefile                            # includes letta-up / letta-down targets
├── .env.example                        # includes LETTA_BASE_URL, LETTA_TOKEN
├── AGENTS.md
├── src/<package>/
│   ├── config/
│   │   ├── settings.py                 # pydantic-settings (+ letta_base_url, letta_token)
│   │   ├── llm_client.py               # Letta(...) client factory
│   │   └── prompts.py
│   ├── agents/
│   │   ├── orchestrator.py             # client.agents.messages.create wrapper
│   │   └── example_agent.py            # client.agents.create with tools and memory blocks
│   ├── tools/
│   │   └── example_tools.py            # Plain functions (registered server-side via upsert_from_function)
│   └── ui/
│       └── components.py
├── tests/
│   ├── conftest.py
│   ├── test_example_tools.py           # Direct function tests
│   └── test_settings.py
├── docker/
├── docs/
├── scripts/
└── playground/notebook.py
```

## Architecture

```
                ┌──────────────────────┐
                │      Letta server     │   ← runs in Docker on :8283
                │  (persistent state)   │
                └──────────┬───────────┘
                           ▲ HTTP
                           │
User Query                 │
    │                      │
    ▼                      │
┌────────────────────┐     │
│   Orchestrator      │ ───┘  ← client.agents.messages.create(agent_id, messages=[...])
└──────────┬──────────┘
           │
           ▼
┌─────────────────────────────────┐
│  Researcher agent (server-side)  │  ← memory_blocks=[human, persona]
│   tool_ids = [web_search, calc]  │
└──┬───────────────────────────┬──┘
   │                           │
   ▼                           ▼
┌──────────────┐         ┌──────────────┐
│ web_search   │         │ calculator   │   ← Registered via client.tools.upsert_from_function
└──────────────┘         └──────────────┘
```

### Key patterns

- **Client/server** — `Letta(base_url=..., token=...)` is the client. The server holds all state.
- **Tool registration** — `client.tools.upsert_from_function(func=my_tool)` ships the function definition to the server; reference it later by `id`.
- **Agent creation** — `client.agents.create(name, memory_blocks=[...], tool_ids=[...], model="anthropic/claude-...", embedding="letta/letta-free")` returns an agent record; persist its `id`.
- **Memory blocks** — `human` (what the agent knows about the user) and `persona` (who the agent is) are first-class.
- **Sending messages** — `client.agents.messages.create(agent_id, messages=[{"role": "user", "content": ...}])` returns a list of messages; the assistant's reply has `message_type == "assistant_message"`.
- **Configuration** — `pydantic-settings` loads from `.env`; Letta server reads its own provider credentials from its environment.

## Adding a new tool

1. **Create tool function** in `src/<package>/tools/my_tools.py`:

   ```python
   def fetch_data(query: str) -> dict:
       """Fetch data for the given query."""
       return {"result": "..."}
   ```

2. **Register it on the server in your agent factory:**

   ```python
   from letta_client import Letta
   from <package>.config.llm_client import build_llm
   from <package>.tools.my_tools import fetch_data

   def build_my_agent() -> tuple[Letta, str]:
       client = build_llm()
       my_tool = client.tools.upsert_from_function(func=fetch_data)
       agent = client.agents.create(
           name="my_agent",
           memory_blocks=[
               {"label": "human", "value": "User"},
               {"label": "persona", "value": "You are a specialist agent for ..."},
           ],
           tool_ids=[my_tool.id],
           model="anthropic/claude-sonnet-4-6",
           embedding="letta/letta-free",
       )
       return client, agent.id
   ```

3. **Use it from orchestrator** — same pattern as the example researcher.

4. **Write tests** in `tests/test_my_tools.py`:

   ```python
   def test_fetch():
       assert "result" in fetch_data("foo")
   ```

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `anthropic` | One of `anthropic`, `bedrock`, `openai` (selects the model handle sent to Letta) |
| `ANTHROPIC_API_KEY` | | Forwarded to the Letta container by `make letta-up` |
| `MODEL_ID` | `claude-sonnet-4-6` | Used as `anthropic/<id>` in agent.create |
| `OPENAI_API_KEY` | | OpenAI key (for the Letta server) |
| `OPENAI_MODEL_ID` | `gpt-4o-mini` | |
| `AWS_REGION` | `us-east-1` | |
| `BEDROCK_MODEL_ID` | `anthropic.claude-sonnet-4-6-v1:0` | |
| `LETTA_BASE_URL` | `http://localhost:8283` | URL of the Letta server |
| `LETTA_TOKEN` | | Optional auth token |
| `MAX_TOKENS` | `2048` | |
| `TEMPERATURE` | `0.7` | |
| `LOG_LEVEL` | `INFO` | |

## Makefile commands

| Command | Description |
|---------|-------------|
| `make install` | Installs dependencies and pre-commit hooks |
| `make letta-up` | **Starts the Letta server** in Docker on `:8283` |
| `make letta-down` | Stops and removes the Letta server container |
| `make run` | CLI: runs the default query (requires server) |
| `make repl` | CLI: REPL |
| `make ui` | Streamlit UI |
| `make test` | pytest |
| `make lint` | Ruff |
| `make typecheck` | `ty` |
| `make format` | Ruff format |
| `make docs` | MkDocs serve |
| `make docker-build` | Build Docker image (your app, not Letta) |
| `make docker-run` | Run container |
| `make clean` | Clean caches |

## Documentation

```bash
make docs
```

## Update an existing project

```bash
uvx copier update --defaults
```
