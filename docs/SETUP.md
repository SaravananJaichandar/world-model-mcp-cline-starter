# Setup

## Prerequisites

- Python 3.11 or newer
- VS Code with the [Cline extension](https://cline.bot) installed
- A project path that does not contain a space in its parent path (macOS defaults are fine; corporate paths with spaces are handled by the shipped v0.11.0 quoting fix but bundled starter configs assume the fix is present)

## Install

```bash
git clone https://github.com/SaravananJaichandar/world-model-mcp-cline-starter
cd world-model-mcp-cline-starter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Set up the memory layer

```bash
world-model install-cline --project-dir .
```

Creates:
- `.claude/world-model/` — SQLite fact graph (same location the Claude Code, Cursor, and Continue adapters use, so all four runtimes share memory)
- `.cline/mcp.json` — Cline MCP server registration with `world-model` entry, `disabled: false`, `autoApprove: []`

To install into the global Cline config instead of this project, pass `--global`. That writes into `~/.cline/mcp.json` so every workspace can reach the server (each workspace still gets its own DB unless `WORLD_MODEL_DB_PATH` is overridden).

Verify:

```bash
world-model doctor --project-dir .
```

Expected: passes on `.cline/mcp.json` present, valid JSON, `world-model` entry registered, DB directory exists.

## Seed the starter facts

```bash
python scripts/seed_starter_facts.py
```

Populates the graph with 5 constraints and 1 bug_fix reflection. Idempotent, safe to re-run.

Verify:

```bash
world-model status --project-dir .
```

Expected: 5 constraints, 1 fact (the bug_fix), no events yet (they populate as you use Cline).

## Open in Cline

Launch VS Code and open the starter folder. The Cline extension picks up `.cline/mcp.json` automatically. In Cline's Settings > MCP Servers, verify:

- `world-model` is listed
- Status: `Connected`

If not, use the reload button in the MCP Servers panel.

In Cline's chat, verify by asking:

> List all MCP tools available from the world-model server.

Expected: the 28 world-model tools appear, including `query_fact`, `get_constraints`, `get_injection_context`, `verify_retrieval`, etc.

## The `.clinerules` file

This starter ships a `.clinerules` file at the repo root that instructs Cline's agent to consult the world-model tools before any edit under `app/`. Cline reads this file automatically when the workspace is opened.

You can inspect or edit it:

```bash
cat .clinerules
```

If you want to disable automatic consultation and drive it purely from prompts, delete or rename the file. The MCP tools remain callable either way.

## Run the demo app

```bash
uvicorn app.main:app --reload
```

Then in another terminal:

```bash
curl -X POST http://localhost:8000/users -H "Content-Type: application/json" \
  -d '{"email":"a@b.com","password":"hunter2"}'

curl http://localhost:8000/users/1
curl http://localhost:8000/health
```

## Tests

```bash
pytest tests/
```

Five auth tests should pass. These are illustrative; the point of the starter is what the memory layer does when Cline consults it, not what the tests cover.

## Uninstall

```bash
rm -rf .claude/world-model/
rm -f .cline/mcp.json
rm -f .clinerules
pip uninstall world-model-mcp
```

The demo app files stay; the memory-layer scaffolding is removed.
