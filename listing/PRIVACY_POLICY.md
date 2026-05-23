# Privacy Policy — PruneKit

**Last updated:** May 22, 2026

This policy applies to **PruneKit** (GitHub App and GitHub Action).

## Summary

PruneKit analyzes repository contents you explicitly connect via GitHub Actions or App installation. AI processing is performed through the **Cursor SDK**. We do not sell your source code.

## Data we process

| Data | Purpose | Stored by PruneKit? |
|------|---------|----------------------|
| Repository source code & docs | Cleanup audit and optional apply | No — processed in CI or Cursor runtime |
| `CURSOR_API_KEY` | Authenticate Cursor SDK | No — stays in your GitHub Secrets |
| GitHub metadata (repo, PR, org id) | Automation, PR comments, billing | Minimal (App backend) |
| Marketplace billing events | Pro plan activation | Yes — org id, plan, status |

## Third parties

- **GitHub** — hosts code, Actions, Marketplace billing
- **Cursor** — AI agent processing ([Cursor privacy](https://cursor.com/privacy))

## Retention

- Action: reports live in your repo under `.cleanup/` only
- App: installation record while installed; deleted on uninstall

## Contact

- Support: https://github.com/nico-builds/prunekit-app/issues
- Email: *(add support@yourdomain.com before Marketplace submission)*

## Changes

Material updates will be noted in the repository changelog.
