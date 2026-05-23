# PruneKit Codebase Cleanup

[![GitHub Marketplace](https://img.shields.io/badge/Marketplace-PruneKit%20Codebase%20Cleanup-24292e?style=flat&logo=github)](https://github.com/marketplace)

**PruneKit** — AI-powered repository cleanup for GitHub Actions, built on the [Cursor SDK](https://cursor.com/docs/sdk) and **Composer 2.5**.

Prune dead code, unused files, and redundant documentation. Map correlated docs. Optionally apply verified cleanups. Reports land in `.cleanup/`.

Part of the [PruneKit](https://github.com/nico-builds/prunekit-app) product family.

## What it does

| Phase | Output |
|-------|--------|
| Audit | Unused code, orphan dirs, stale configs |
| Doc map | Correlation clusters + mermaid diagram |
| Plan | Prioritized HIGH/MEDIUM/LOW actions |
| Apply *(optional)* | Removals, doc merges, link fixes |
| Report | `.cleanup/CLEANUP_REPORT.md` |

## Prerequisites

1. [Cursor API key](https://cursor.com/dashboard/integrations)
2. Repository secret: **`CURSOR_API_KEY`**

> SDK usage is billed to your Cursor account ([usage dashboard](https://cursor.com/dashboard/usage)).

## Quick start

```yaml
name: PruneKit audit

on:
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: PruneKit codebase cleanup (dry run)
        uses: nico-builds/prunekit-cleanup-action@v1
        with:
          cursor-api-key: ${{ secrets.CURSOR_API_KEY }}
          mode: dry-run
```

### Apply on demand

```yaml
on:
  workflow_dispatch:
    inputs:
      mode:
        type: choice
        options: [dry-run, apply]
        default: dry-run

permissions:
  contents: write

jobs:
  cleanup:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: nico-builds/prunekit-cleanup-action@v1
        with:
          cursor-api-key: ${{ secrets.CURSOR_API_KEY }}
          mode: ${{ inputs.mode }}
      - uses: actions/upload-artifact@v4
        with:
          name: prunekit-reports
          path: .cleanup/
```

## Inputs

| Input | Default | Description |
|-------|---------|-------------|
| `cursor-api-key` | — | Cursor API key (required) |
| `mode` | `dry-run` | `dry-run` or `apply` |
| `docs-only` | `false` | Documentation only |
| `code-only` | `false` | Code/files only |
| `exclude` | `''` | Comma-separated protected paths |
| `working-directory` | workspace root | Subdirectory to analyze |

## Install the PruneKit GitHub App

For PR comments, scheduled cleanups, and Pro features: [PruneKit on GitHub Marketplace](https://github.com/marketplace) *(listing pending)*.

## License

MIT
