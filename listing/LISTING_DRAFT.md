# GitHub Marketplace listing — PruneKit Action

## Identity

| Field | Value |
|-------|-------|
| **Action name** | `PruneKit Codebase Cleanup` |
| **Repository** | `nico-builds/prunekit-cleanup-action` |
| **Primary category** | Code quality |
| **Secondary category** | Continuous integration |
| **Tagline** | Prune dead code, unused files, and redundant docs |

## Short description

> PruneKit audits repositories for unused code, redundant files, and overlapping documentation using the Cursor SDK (Composer 2.5). Generates `.cleanup/` reports in CI; optionally applies verified cleanups.

## Release notes — v1.0.0

```markdown
## PruneKit Codebase Cleanup v1.0.0

Initial Marketplace release.

### Features
- Multi-phase cleanup: audit, doc correlation map, plan, optional apply
- Composer 2.5 via Cursor SDK
- Reports under `.cleanup/`

### Usage
uses: nico-builds/prunekit-cleanup-action@v1
with:
  cursor-api-key: ${{ secrets.CURSOR_API_KEY }}
  mode: dry-run
```

## Keywords

`prune`, `cleanup`, `dead code`, `documentation`, `cursor`, `technical debt`, `repo hygiene`

## Pricing

**Free** Action listing. Users provide `CURSOR_API_KEY` and pay Cursor for SDK usage.

Pro features ship via the **PruneKit GitHub App**.
