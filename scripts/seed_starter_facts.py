#!/usr/bin/env python3
"""Seed the world-model graph with 5 constraints + 1 bug_fix reflection.

Run once after `world-model install-cline --project-dir .`.
Idempotent: if the constraints already exist, they are updated rather
than duplicated.

The constraints are all real-world Python patterns worth teaching an
agent that will edit this codebase. The bug_fix reflection captures a
real timing-attack vector in `app/auth.py:42` that the graph will
surface whenever Cline queries the world-model tools about that file.
"""

import asyncio
import sys
from datetime import datetime, timezone
from pathlib import Path

from world_model_server.config import Config
from world_model_server.knowledge_graph import KnowledgeGraph
from world_model_server.models import Constraint, Fact


CONSTRAINTS = [
    Constraint(
        constraint_type="linting",
        rule_name="logger-not-print",
        file_pattern="app/**/*.py",
        description=(
            "Use `logger.debug/info/warning/error()` instead of `print()`. "
            "Production logs route through structured logging; print() "
            "bypasses formatting, log levels, and the observability pipeline."
        ),
        examples=[{"incorrect": "print('user created')", "correct": "logger.info('user created')"}],
        severity="error",
    ),
    Constraint(
        constraint_type="linting",
        rule_name="no-bare-except",
        file_pattern="app/**/*.py",
        description=(
            "Never use `except:` without a specific exception class. Bare "
            "except catches KeyboardInterrupt and SystemExit, hiding "
            "control-flow signals from the runtime."
        ),
        examples=[
            {
                "incorrect": "try:\n    do_thing()\nexcept:\n    pass",
                "correct": "try:\n    do_thing()\nexcept ValueError:\n    pass",
            }
        ],
        severity="error",
    ),
    Constraint(
        constraint_type="api_contract",
        rule_name="use-status-201-on-create",
        file_pattern="app/routes/**/*.py",
        description=(
            "POST endpoints that create a resource must return HTTP 201, "
            "not 200. Consumers use the status code to distinguish "
            "creation from update/upsert."
        ),
        examples=[
            {
                "incorrect": "@router.post('', status_code=200)",
                "correct": "@router.post('', status_code=status.HTTP_201_CREATED)",
            }
        ],
        severity="warning",
    ),
    Constraint(
        constraint_type="architecture",
        rule_name="always-await-async-db",
        file_pattern="app/**/*.py",
        description=(
            "SQLAlchemy AsyncSession calls (session.execute, session.get, "
            "session.commit, session.refresh) must be awaited. A missing "
            "await returns a coroutine object that FastAPI serializes as "
            "an empty dict."
        ),
        examples=[
            {
                "incorrect": "user = session.get(User, user_id)",
                "correct": "user = await session.get(User, user_id)",
            }
        ],
        severity="error",
    ),
    Constraint(
        constraint_type="style",
        rule_name="no-console-log",
        file_pattern="**/*.ts",
        description=(
            "Use `logger.debug()` not `console.log()` in TypeScript source. "
            "Production logs route through pino; console.log bypasses "
            "formatting and floods stdout."
        ),
        examples=[{"incorrect": "console.log('debug')", "correct": "logger.debug('debug')"}],
        severity="error",
    ),
]


BUG_FIX_REFLECTION = Fact(
    id="starter-bugfix-timing-attack",
    fact_text=(
        "JWT signature validation must use timing-safe compare "
        "(hmac.compare_digest) not string ==. String equality leaks "
        "timing information about how many bytes matched, which is a "
        "classic timing-attack vector."
    ),
    valid_at=datetime.now(timezone.utc),
    evidence_type="bug_fix",
    evidence_path="app/auth.py:42",
    status="canonical",
    source_tool="starter-seed",
    confirmer="user",
    content_type="rule",
    influence_state="approved",
)


async def main() -> None:
    config = Config(db_path=".claude/world-model")
    if not Path(config.db_path).exists():
        print(
            "error: .claude/world-model/ does not exist. Run "
            "`world-model install-cline --project-dir .` first.",
            file=sys.stderr,
        )
        sys.exit(1)

    kg = KnowledgeGraph(config.db_path)
    await kg.initialize()

    for constraint in CONSTRAINTS:
        await kg.create_or_update_constraint(constraint)
        print(f"seeded constraint: {constraint.rule_name}")

    await kg.create_fact(BUG_FIX_REFLECTION)
    print(f"seeded bug_fix reflection: {BUG_FIX_REFLECTION.id}")

    print("\nseeded 5 constraints + 1 bug_fix reflection")
    print("try: world-model status")


if __name__ == "__main__":
    asyncio.run(main())
