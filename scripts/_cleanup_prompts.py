"""Prompt templates for the comprehensive codebase cleanup agent."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CleanupScope:
    apply: bool
    docs_only: bool
    code_only: bool
    excludes: list[str]


def _exclude_block(excludes: list[str]) -> str:
    if not excludes:
        return ""
    lines = "\n".join(f"- `{p}`" for p in excludes)
    return f"""
## Paths to exclude (never delete or merge)
{lines}
"""


def _mode_block(scope: CleanupScope) -> str:
    if scope.apply:
        return (
            "**MODE: APPLY** — You may modify and delete files. "
            "Follow the plan; prefer small, reviewable diffs."
        )
    return (
        "**MODE: DRY RUN** — Do NOT modify or delete any files. "
        "Produce reports and plans only."
    )


def phase1_audit(scope: CleanupScope) -> str:
    focus = []
    if scope.docs_only:
        focus.append("documentation files and doc-related directories only")
    elif scope.code_only:
        focus.append("source code, configs, and assets only (skip markdown docs except README pointers)")
    else:
        focus.append("the entire repository")

    return f"""You are a senior staff engineer running a **comprehensive codebase cleanup audit**.

{_mode_block(scope)}

Scope: {", ".join(focus)}.
{_exclude_block(scope.excludes)}

## Phase 1 — Discovery & audit

Systematically explore the repository. Use search, imports, references, git history hints, and directory structure.

### Code & structure (skip if docs-only)
1. **Unused files** — never imported, required, or referenced (build scripts, CI, HTML, etc.)
2. **Unused exports & dead code** — functions, classes, constants with zero references
3. **Redundant modules** — duplicate utilities doing the same thing; pick a canonical one
4. **Orphan directories** — empty folders or trees disconnected from the project
5. **Stale artifacts** — generated output checked in, old backups (`*.bak`, `copy of`), temp files
6. **Obsolete config** — unused env examples, dead CI jobs, deprecated feature flags

### Documentation (skip if code-only)
7. **All doc locations** — `README*`, `docs/`, `*.md`, `*.mdx`, ADRs, changelogs, wiki folders
8. **Redundant docs** — same topic covered in multiple places
9. **Stale docs** — describe removed features or wrong commands

## Output format (use exactly these headings)

# Cleanup Audit Report

## Repository snapshot
Brief layout summary (top-level dirs and purpose).

## Unused & redundant code
| Path / symbol | Evidence | Confidence (HIGH/MEDIUM/LOW) | Proposed action |

## Unused files & directories
| Path | Evidence | Confidence | Proposed action |

## Documentation inventory
| Path | Topic / audience | Freshness (OK/STALE/UNKNOWN) |

## Initial findings summary
- Counts by confidence level
- Top 5 highest-impact cleanups
- Risks or areas needing human review

Be thorough. Cite evidence (e.g. "0 importers", "superseded by X"). Do not skip nested directories.
"""


def phase2_doc_map(scope: CleanupScope) -> str:
    if scope.code_only:
        return ""

    return f"""## Phase 2 — Documentation correlation map

Based on your Phase 1 audit, build a **documentation correlation map**.

{_mode_block(scope)}
{_exclude_block(scope.excludes)}

For every documentation file (markdown, mdx, rst in docs trees):

1. Assign a **topic cluster** (e.g. "getting-started", "auth", "deployment", "api-reference")
2. Mark **relationships** between files:
   - `DUPLICATE` — same content, different path
   - `SUBSET` — A is mostly contained in B
   - `OVERLAP` — partial shared content
   - `COMPLEMENT` — related but distinct; keep separate
   - `CONFLICT` — contradictory instructions
3. Nominate a **canonical file** per cluster (prefer root README, official docs/, or most complete doc)

## Output format

# Documentation Correlation Map

## Clusters
### Cluster: <name>
- **Canonical target:** `<path>`
- **Members:**
  - `<path>` — relationship to canonical, merge recommendation (MERGE / KEEP / REVIEW)

## Merge groups (actionable)
| Source file(s) | Merge into | Rationale | Confidence |

## Cross-link updates needed
List internal links that will break or should be updated after merges.

## Visual overview
A mermaid diagram (`graph TD` or `graph LR`) showing doc clusters and merge arrows.

If **MODE: DRY RUN**, also say you will write this map to `.cleanup/DOC_CORRELATION_MAP.md` in the next phase when applying.
"""


def phase3_plan(scope: CleanupScope) -> str:
    return f"""## Phase 3 — Consolidated cleanup plan

Synthesize Phase 1 and Phase 2 into one actionable plan.

{_mode_block(scope)}
{_exclude_block(scope.excludes)}

## Output format

# Cleanup Plan

## Execution order
Numbered steps (dependencies first — e.g. merge docs before deleting duplicates).

## Code removals
| Item | Action | Confidence | Preconditions |

## Doc merges
| Sources | Target | Sections to preserve | Confidence |

## Files to create/update
- `.cleanup/CLEANUP_PLAN.md` — this plan (write in apply mode)
- `.cleanup/DOC_CORRELATION_MAP.md` — correlation map (if not code-only)

## Deferred (LOW confidence or needs human)
Items you are **not** auto-removing; explain why.

## Safety checks before deletion
List verification commands you will run (tests, build, grep for references).

{"**If DRY RUN:** Write the plan content above only in your response. Do not create files yet." if not scope.apply else "**If APPLY:** After this message, you will execute the plan in subsequent steps."}
"""


def phase4_execute_code(scope: CleanupScope) -> str:
    if scope.docs_only:
        return ""

    return f"""## Phase 4 — Execute code & structure cleanup

{_mode_block(scope)}
{_exclude_block(scope.excludes)}

Execute the **HIGH and MEDIUM confidence** items from the Cleanup Plan.

Rules:
1. **Verify references** before every delete — grep importers, dynamic imports, config references
2. **Remove unused code** — delete dead files, empty dirs, unreferenced exports; fix resulting broken imports
3. **Consolidate duplicates** — merge into canonical module; update all imports; then delete redundant files
4. **Never delete** LOW confidence items — list them in `.cleanup/DEFERRED.md`
5. **Never touch** excluded paths
6. Prefer minimal diffs; one logical change at a time

After changes:
- Run available tests / lint / typecheck if the project has them
- Note any failures in your response

Summarize every file deleted and every module consolidated.
"""


def phase4_execute_docs(scope: CleanupScope) -> str:
    if scope.code_only:
        return ""

    return f"""## Phase 5 — Execute documentation cleanup

{_mode_block(scope)}
{_exclude_block(scope.excludes)}

Using the Documentation Correlation Map and Cleanup Plan:

1. **Merge** correlated docs into each cluster's canonical file
   - Preserve unique sections; deduplicate boilerplate
   - Keep accurate commands, version numbers, and links
   - Add a short "Previously documented in" note at the bottom when merging major files
2. **Delete** source files only after content is merged and links updated
3. **Update cross-references** — README, other docs, code comments pointing at old paths
4. **Write artifacts:**
   - `.cleanup/DOC_CORRELATION_MAP.md` — final map with merge status
   - `.cleanup/DOC_REDIRECTS.md` — old path → new path for anything removed

Do not leave broken internal links. If two docs conflict, prefer the more recently accurate one and note the resolution in DEFERRED.md.
"""


def phase5_finalize(scope: CleanupScope) -> str:
    return f"""## Final phase — Verification & report

{_mode_block(scope)}

1. Re-scan for **broken imports**, **broken doc links**, and **orphaned references** from your changes
2. Run test/lint/build commands if available; report results
3. Write **`.cleanup/CLEANUP_REPORT.md`** containing:
   - Date and mode (dry-run summary vs applied changes)
   - Files deleted (with counts)
   - Docs merged (source → target table)
   - Doc correlation summary (cluster list)
   - Deferred items (`.cleanup/DEFERRED.md` if any)
   - Recommended follow-ups for the human reviewer
   - `agent_id` reminder for resuming: tell the user they can continue with the resume agent

{"For DRY RUN: Write `.cleanup/CLEANUP_PLAN.md` and `.cleanup/DOC_CORRELATION_MAP.md` (if applicable) with the plans from earlier phases — still no deletions." if not scope.apply else "Confirm all HIGH-confidence planned work is done or explicitly deferred."}

Give a concise executive summary at the end.
"""


def phases_for_scope(scope: CleanupScope) -> list[tuple[str, str]]:
    """Return (label, prompt) pairs in execution order."""
    out: list[tuple[str, str]] = [("Audit", phase1_audit(scope))]

    p2 = phase2_doc_map(scope)
    if p2:
        out.append(("Doc correlation map", p2))

    out.append(("Cleanup plan", phase3_plan(scope)))

    if scope.apply:
        p4c = phase4_execute_code(scope)
        if p4c:
            out.append(("Execute code cleanup", p4c))
        p4d = phase4_execute_docs(scope)
        if p4d:
            out.append(("Execute doc cleanup", p4d))

    out.append(("Finalize", phase5_finalize(scope)))
    return out
