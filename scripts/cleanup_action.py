#!/usr/bin/env python3
"""GitHub Action entrypoint for Cursor AI Codebase Cleanup."""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cursor_sdk import Agent, CursorAgentError, LocalAgentOptions

from _cleanup_prompts import CleanupScope, phases_for_scope
from _shared import require_api_key


def _truthy(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}


def parse_scope_from_env() -> tuple[CleanupScope, str]:
    docs_only = _truthy(os.environ.get("CLEANUP_DOCS_ONLY", "false"))
    code_only = _truthy(os.environ.get("CLEANUP_CODE_ONLY", "false"))
    if docs_only and code_only:
        print("::error::Cannot set both docs-only and code-only.", file=sys.stderr)
        sys.exit(1)

    mode = os.environ.get("CLEANUP_MODE", "dry-run").strip().lower()
    apply = mode == "apply"

    default_excludes = [
        "node_modules",
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "dist",
        "build",
        ".cleanup",
    ]
    extra = os.environ.get("CLEANUP_EXCLUDE", "").strip()
    excludes = default_excludes + [p.strip() for p in extra.split(",") if p.strip()]
    excludes = list(dict.fromkeys(excludes))

    workspace = os.environ.get("CLEANUP_WORKING_DIRECTORY", "").strip()
    if not workspace:
        workspace = os.environ.get("GITHUB_WORKSPACE", os.getcwd())
    cwd = str(Path(workspace).expanduser().resolve())
    if not Path(cwd).is_dir():
        print(f"::error::Working directory does not exist: {cwd}", file=sys.stderr)
        sys.exit(1)

    scope = CleanupScope(
        apply=apply,
        docs_only=docs_only,
        code_only=code_only,
        excludes=excludes,
    )
    return scope, cwd


def stream_assistant(run) -> None:
    for message in run.messages():
        if message.type != "assistant":
            continue
        for block in message.message.content:
            if block.type == "text":
                print(block.text, end="", flush=True)
    print()


def run_phase(agent, label: str, prompt: str) -> None:
    print(f"\n{'=' * 60}\nPhase: {label}\n{'=' * 60}\n", file=sys.stderr)
    run = agent.send(prompt)
    print(f"run_id={run.id}", file=sys.stderr)
    stream_assistant(run)
    result = run.wait()
    if result.status == "error":
        print(f"::error::Phase '{label}' failed: {result.id}", file=sys.stderr)
        sys.exit(2)


def main() -> None:
    api_key = require_api_key()
    scope, cwd = parse_scope_from_env()

    mode_label = "APPLY" if scope.apply else "DRY RUN"
    print(f"::notice::Cursor codebase cleanup [{mode_label}] → {cwd}")
    if scope.apply:
        print("::warning::Apply mode will modify files. Ensure this runs on a branch you can review.")

    phases = phases_for_scope(scope)

    try:
        with Agent.create(
            model="composer-2.5",
            api_key=api_key,
            local=LocalAgentOptions(cwd=cwd, setting_sources=[]),
        ) as agent:
            print(f"agent_id={agent.agent_id}", file=sys.stderr)

            opener = (
                "You are starting a multi-phase codebase cleanup session in CI. "
                "Complete each phase fully before moving on. "
                "All artifacts go under `.cleanup/` in the repo root. "
                f"Repository root: `{cwd}`"
            )
            run_phase(agent, "Initialize", opener)

            for label, prompt in phases:
                run_phase(agent, label, prompt)

            print(f"::notice::Cleanup finished. agent_id={agent.agent_id}")
    except CursorAgentError as err:
        print(f"::error::Startup failed: {err.message}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
