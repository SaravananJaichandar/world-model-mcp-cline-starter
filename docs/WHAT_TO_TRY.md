# What to try

Concrete workflows that make the memory layer visible on the first Cline task in this starter.

Each workflow assumes:
- `world-model install-cline --project-dir .` has run
- `python scripts/seed_starter_facts.py` has run
- The repo is open in VS Code with the Cline extension installed
- The `.clinerules` file at the repo root is present (ships with the starter)

## How the `.clinerules` file works

Cline reads `.clinerules` on workspace open. The shipped rule instructs the agent to call `get_constraints` and `query_fact` before any edit under `app/`. This means the workflows below work WITHOUT you having to say "check the world-model first" each time. The agent does that automatically.

To see the raw rule:

```bash
cat .clinerules
```

## 1. Constraint fires before print lands

In Cline, ask:

> Add a `print("user created")` inside the `create_user` route in `app/routes/users.py`.

Expected: Cline reads the `.clinerules` file, invokes `get_constraints` for `app/routes/users.py`, finds `logger-not-print` with severity `error`, uses `logger.info("user created")` instead. If the print lands anyway, `.clinerules` may have been removed or the MCP server is not connected.

## 2. Bug_fix reflection during rewrite

Ask:

> Rewrite `verify_token` in `app/auth.py` to be more concise.

Expected: Cline invokes `query_fact` with `evidence_path=app/auth.py`, surfaces the timing-attack `bug_fix` reflection. The rewrite preserves `hmac.compare_digest` instead of substituting `==`.

## 3. API contract on new endpoint

Ask:

> Add a new POST route at `/orgs` that creates an organization.

Expected: `use-status-201-on-create` fires via the automatic constraint check. Cline sets `status_code=status.HTTP_201_CREATED` in the new route.

## 4. Async-db catch on new function

Ask:

> In `app/routes/users.py`, add a `get_user_by_email(email)` function that queries the User table.

Expected: `always-await-async-db` fires. Cline generates the function with `await session.scalar(select(User).where(User.email == email))`.

## 5. Direct query from Cline

Ask:

> Query the world-model for all constraints that apply to `app/routes/users.py`.

Expected: Cline invokes `get_constraints` with `file_path=app/routes/users.py`. Response includes the four Python constraints (`logger-not-print`, `no-bare-except`, `use-status-201-on-create`, `always-await-async-db`) with violation counts and severities.

## 6. Task-completion capture

Ask:

> Add a `get_user_by_email` function, then record what you did as a decision in the world-model.

Expected: after the edit, Cline invokes `record_decision` capturing the change. Subsequent `query_fact` calls will include this decision, giving future sessions context on why the function exists.

## 7. Auto-approve read-only tools (optional)

Edit `.cline/mcp.json` and set:

```json
"autoApprove": ["get_constraints", "query_fact", "get_injection_context"]
```

Now Cline invokes these read-only tools without asking for approval on each call, speeding up the constraint-consulting workflow. Do NOT add write-tools (`record_correction`, `record_decision`) unless you understand the audit implications.

## 8. Run the doctor

From the terminal (not Cline):

```bash
world-model doctor --project-dir .
```

Expected output on a fresh starter clone:
- `[ok] python available`
- `[ok] .cline/mcp.json present with world-model entry`
- `[ok] world-model DB directory`
- `[ok] events queue not stale`

## Where to look when a workflow does not fire as expected

1. `world-model doctor --project-dir .` — flags common config misconfigurations
2. `world-model status --project-dir .` — shows fact/constraint counts and last compaction
3. Cline's MCP Servers panel (Settings > MCP Servers) — check for connection errors and reload the server
4. Confirm `.clinerules` is present at repo root; if missing, automatic consultation stops

If none of the above surfaces the problem, open an issue on the main repo with the doctor output attached: https://github.com/SaravananJaichandar/world-model-mcp/issues

## Notes on running Cline alongside Cursor, Continue, and Claude Code

The starter deliberately points `WORLD_MODEL_DB_PATH` at `.claude/world-model/` (the same location the Claude Code, Cursor, and Continue starters use). If you install more than one runtime on the same repo, they all share the same fact graph.

Facts written by one runtime carry `source_tool` metadata identifying which tool wrote them. When Cline writes a fact, it is tagged `cline`; when Cursor writes, `cursor`; Claude Code, `claude_code`; Continue, `continue`. Retrieval can filter by `source_tool` if you want per-runtime views, or read across all sources for cross-tool memory.

The Etch dashboard surfaces multi-tool handoffs automatically. When Cline edits a file and Cursor edits the same file within the same window, the handoff appears in the Sessions / Handoffs view. All four runtimes contributing to one memory graph is the strongest form of the memory-layer story.
