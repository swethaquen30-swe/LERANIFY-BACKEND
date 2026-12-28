# Learnify CI/CD Integration Guide (GitHub Actions)

**Template Location:** `testing/ci/workflows/` (NOT yet copied to root `.github/workflows/` — awaiting explicit approval)

## Workflows Included (5 Templates)

| Workflow File | Triggers | Runner | Artifacts | Purpose |
| --- | --- | --- | --- | --- |
| `full-qa-regression.yml` | `workflow_dispatch` | `ubuntu-latest` | `part-website`, `part-mobile`, `part-security`, `part-performance`, `part-backend`, **`learnify-master-qa-reports`** | Unified parallel regression → `consolidate` job with full GitHub Step Summary table |
| `qa-static-and-excel.yml` | `push`, `pull_request`, `workflow_dispatch` | `ubuntu-latest` | `learnify-qa-static-reports` | `php -l`, Python `compileall`, strict OOXML Excel validation, static security audit, coverage audit, consolidated reports |
| `qa-website-playwright.yml` | `pull_request`, `workflow_dispatch` | `ubuntu-latest` | `learnify-playwright-reports` | Builds `learnify-web`, runs 298 Playwright Chromium specs in safe mock mode, posts Step Summary |
| `qa-mobile-espresso.yml` | `workflow_dispatch` | `ubuntu-latest` (KVM) | `learnify-espresso-reports` | Emulator template for the **separate `Learnify2` Android repository** |
| `qa-performance-k6.yml` | `workflow_dispatch` only | `ubuntu-latest` | `learnify-k6-reports` | Manual staging-only k6 run guarded by `LEARNIFY_STAGING_BASE_URL` secret (`PERF_ALLOW_WRITES=false`) |

## Safety Controls
- `permissions: contents: read` on every workflow.
- Zero production DB access, zero ngrok exposure, zero hardcoded credentials.
- Heavy/dynamic performance runs are strictly `workflow_dispatch` only.

## Promoting to Root `.github/workflows/` (When Approved)
```powershell
New-Item -ItemType Directory -Force -Path .github\workflows | Out-Null
Copy-Item testing\ci\workflows\full-qa-regression.yml .github\workflows\
Copy-Item testing\ci\workflows\qa-static-and-excel.yml .github\workflows\
Copy-Item testing\ci\workflows\qa-website-playwright.yml .github\workflows\
Copy-Item testing\ci\workflows\qa-performance-k6.yml .github\workflows\
# Copy qa-mobile-espresso.yml into the separate Learnify2 repository instead.
```
