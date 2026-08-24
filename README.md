# world-model-mcp Cline starter

A cloneable, immediately-usable reference showing how to wire [world-model-mcp](https://github.com/SaravananJaichandar/world-model-mcp) into a real Python project running under [Cline](https://cline.bot), the autonomous VS Code coding agent.

Fork this, install, and see the memory layer show up as MCP tools that Cline consults automatically on every edit under `app/`, courtesy of the shipped `.clinerules` file.

## What you get in 60 seconds

- **5 learned constraints** already in the graph, consulted via the `get_constraints` MCP tool on every edit
- **1 bug-fix reflection** already indexed, surfaced via `query_fact` when Cline touches `app/auth.py`
- Working **FastAPI + SQLAlchemy** demo app
- `.cline/mcp.json` correctly wired for Cline's MCP config
- `.clinerules` at the repo root that instructs Cline's agent to consult the world-model tools before any edit under `app/`
- Same fact graph location (`.claude/world-model/`) as the Claude Code, Cursor, and Continue starters, so if you run any combination they share memory

## Quickstart

```bash
git clone https://github.com/SaravananJaichandar/world-model-mcp-cline-starter
cd world-model-mcp-cline-starter
pip install -r requirements.txt
world-model install-cline --project-dir .
python scripts/seed_starter_facts.py
```

Open the folder in VS Code with the Cline extension installed. Cline picks up `.cline/mcp.json` and `.clinerules` automatically. Try any of the workflows in [`docs/WHAT_TO_TRY.md`](docs/WHAT_TO_TRY.md).

## What to try

The seeded facts + `.clinerules` file make the memory layer active on the first Cline task:

1. In Cline, ask: *"add a print statement in create_user"*. The `.clinerules` file causes Cline to first call `get_constraints` for `app/routes/users.py`, find `logger-not-print`, use `logger.info(...)` instead.
2. Ask: *"rewrite `verify_token` in `app/auth.py` to be more concise"*. Cline consults `query_fact` for that path, finds the timing-attack `bug_fix` reflection, keeps `hmac.compare_digest`.
3. Ask: *"add a new POST endpoint at `/orgs`"*. Cline consults constraints, finds `use-status-201-on-create`, sets `status_code=201`.
4. Ask: *"add a `get_user_by_email` function to users.py"*. Cline finds `always-await-async-db`, writes with `await`.
5. Ask: *"summarize what the world-model has learned about this repo"*. Cline invokes `query_fact` and `get_constraints`, returns a compact status.

Full walkthrough in [`docs/WHAT_TO_TRY.md`](docs/WHAT_TO_TRY.md).

## Repo layout

```
world-model-mcp-cline-starter/
├── .cline/
│   └── mcp.json                 # Cline MCP server registration
├── .clinerules                  # Workspace-level agent instructions (world-model consult on every edit)
├── .claude/
│   └── world-model/             # SQLite fact graph, shared with other runtimes if installed alongside
├── app/                         # FastAPI + SQLAlchemy demo app
│   ├── main.py
│   ├── auth.py
│   ├── db.py
│   └── routes/{users,health}.py
├── tests/test_auth.py
├── scripts/seed_starter_facts.py
├── requirements.txt             # pins world-model-mcp==0.12.13
└── docs/
    ├── SETUP.md
    └── WHAT_TO_TRY.md
```

## Difference from the Claude Code / Cursor / Continue starters

Same demo app, same seeded constraints, same bug_fix reflection. What differs:

| | Claude Code | Cursor | Continue | Cline |
|---|---|---|---|---|
| MCP config location | `.mcp.json` root | `.cursor/mcp.json` | `.continue/mcpServers/world-model.yaml` | `.cline/mcp.json` |
| Hooks / rules | `.claude/settings.json` hooks | `.cursor/hooks.json` | `.continue/rules/` markdown | `.clinerules` at repo root |
| Enforcement model | Automatic via hooks | Automatic via hooks | Agent-invoked, optional rules | Rules-driven, agent consults before every edit |
| Install command | `world-model setup` | `world-model install-cursor` | `world-model install-continue` | `world-model install-cline` |
| Extra config fields | none | none | `schema: v1` YAML top-level | `disabled: false`, `autoApprove: []` |

All four starters point at the same DB path (`.claude/world-model/`). If you install more than one on the same repo, they all share the same fact graph, and facts carry `source_tool` metadata identifying which runtime wrote them.

Cline's `autoApprove` array is empty in this starter by design. You can add specific tool names (for example `["get_constraints", "query_fact"]`) if you want Cline to invoke those read-only tools without user approval on each call. Do not put write-tools (`record_correction`, `record_decision`) in `autoApprove` unless you understand the audit implications.

## What NOT to expect

- **Not a benchmark suite.** For the contradiction-resolution and Coach-Player benchmarks see [`benchmarks/` in the main repo](https://github.com/SaravananJaichandar/world-model-mcp/tree/main/benchmarks).
- **Not a production reference.** Auth is illustrative, not battle-tested. Do not deploy this app.
- **Not the install path itself.** This is a "here is what it looks like when configured correctly" showcase for developers evaluating whether the memory layer fits their workflow.

## Getting help

- Main repo issues: https://github.com/SaravananJaichandar/world-model-mcp/issues
- Case study on how the memory layer catches its own bugs: [`v011-dogfooding/CASE_STUDY.md`](https://github.com/SaravananJaichandar/world-model-mcp/blob/main/case-studies/v011-dogfooding/CASE_STUDY.md)
- Run `world-model doctor --project-dir .` if the MCP server does not appear in Cline's server list

## License

MIT. Same as the main project.
