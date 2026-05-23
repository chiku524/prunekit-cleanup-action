# Publish checklist — PruneKit Action

Publish **`prunekit-cleanup-action`** to [GitHub Marketplace](https://github.com/marketplace?type=actions).

## Repository

- **Remote:** `https://github.com/nico-builds/prunekit-cleanup-action`
- **Rules:** Public, single `action.yml` at root, **no** `.github/workflows/`

## Steps

### 1. Push to GitHub

```bash
cd github-marketplace/prunekit-cleanup-action
git init
git add .
git commit -m "feat: initial PruneKit cleanup action for Marketplace"
git branch -M main
git remote add origin https://github.com/nico-builds/prunekit-cleanup-action.git
git push -u origin main
```

### 2. Accept Marketplace Developer Agreement

1. Open `action.yml` → **Draft a release**
2. Accept [Developer Agreement](https://docs.github.com/en/site-policy/github-terms/github-marketplace-developer-agreement)
3. Ensure **2FA** is enabled

### 3. Publish v1.0.0

1. **Releases → Draft new release**
2. Tag: `v1.0.0`
3. ✅ **Publish this Action to the GitHub Marketplace**
4. Primary: **Code quality** | Secondary: **Continuous integration**
5. Description from [`LISTING_DRAFT.md`](LISTING_DRAFT.md)
6. **Publish release**

### 4. Create matching git tag for major version

After v1.0.0, users pin:

```yaml
uses: nico-builds/prunekit-cleanup-action@v1
```

Create branch or tag `v1` pointing at v1.0.0 for semver major pinning.

---

## After publish

- [ ] Install PruneKit GitHub App on a test repo
- [ ] Run dry-run workflow with `CURSOR_API_KEY`
- [ ] Link Action README to App repo
- [ ] Begin install count toward 100 for paid App tier

See [`../../prunekit-app/docs/VERIFIED_PUBLISHER_ROADMAP.md`](../../prunekit-app/docs/VERIFIED_PUBLISHER_ROADMAP.md).
