# Learnify Software Testing Framework (`testing/`)

An isolated, maintainable, evidence-backed QA automation, security, performance, Excel test-case management, reporting, and GitHub Actions CI/CD framework for the **Learnify** ecosystem:

- **Mobile App:** Native Android (Java, XML Views, Retrofit/OkHttp, Gradle Kotlin DSL) — `C:\Users\sweth\AndroidStudioProjects\Learnify2` (`com.example.learnify`, physical `vivo V2141`, Android 14 / SDK 34)
- **Web App:** React 19 + TypeScript + Vite 8 + Tailwind CSS 4 — `learnify-web/`
- **Backend API:** Procedural PHP 8.2 + MySQL 8.0.44 (`learnify_db` production read-only + isolated `learnify_test_db`)
- **AI Quiz Backend:** Django 6.0 (`.venv_safe`) at `C:\Users\sweth\Documents\django\learnify_backend` (`127.0.0.1:8000`) + local Python script `C:\learnify_ai\quiz_ai.py`

> **Strict Isolation:** All QA scripts, workbooks, backups, reports, and workflow templates live inside `testing/`. Direct Apache access is blocked by `testing/.htaccess`. Production `learnify_db` remains untouched (`24 tables, 0 diffs`).

---

## Latest Verified Checkpoint (1,200 Unique Test Cases)

**Active Working Workbook:** `testing/test-cases/Complete_Software_Testing_Suite_1200_BATCHB_VERIFIED.xlsx` (`179,454 B`, `ZIP_BAD=None`, `5` sheets, `1,200` unique IDs)  
**Clean Master Workbook (Untouched):** `testing/test-cases/Complete_Software_Testing_Suite.xlsx` (`149,139 B`, `1,200` `Not Executed`)

| Suite | ID Range | Total | Passed | Failed | Blocked | Skipped | Pass % (of 300) | Primary Mode |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Mobile Application Testing** | `MOB-001`–`300` | 300 | **148** | 20 | 132 | 0 | 49.33% | Live `vivo V2141` + static audit + backend fixes |
| **Website Testing** | `WEB-001`–`300` | 300 | **298** | **0** | 0 | 2 | **99.33%** | Playwright Chromium mock mode (`WEB-294/295` Skipped) |
| **Security Testing** | `SEC-001`–`300` | 300 | **102** | 128 | 70 | 0 | 34.00% | Static + live Apache HTTP + `learnify_test_db` SQLi |
| **Load and Performance Testing** | `PERF-001`–`300` | 300 | **33** | 12 | 255 | 0 | 11.00% | Static + baselines + `10-VU` `learnify_test_db` + `EXPLAIN` |
| **TOTAL** | **1,200 unique** | **1,200** | **581** | **160** | **457** | **2** | **48.42%** | **0 `Not Executed` · 0 regressions** |

Consolidated reports for this checkpoint: `testing/documentation/report_generator/output_batchB_verified/` (`HTML`, `JSON`, `JUnit XML`, `CSV`, `master_ci_summary.md`).

---

## Directory Structure

```text
testing/
├── .htaccess                      # Apache 2.4 deny-all protection
├── ci/
│   ├── consolidate_ci_summary.py  # Merges part-* artifacts + emits GitHub Step Summary
│   └── workflows/                 # 5 workflow templates (copy to .github/workflows/ when approved)
│       ├── full-qa-regression.yml     # Master parallel suite -> consolidate + 6 artifacts
│       ├── qa-static-and-excel.yml    # PHP lint, compileall, Excel OOXML, static security
│       ├── qa-website-playwright.yml  # Playwright Chromium mock suite
│       ├── qa-mobile-espresso.yml     # Android emulator template (for Learnify2 repo)
│       └── qa-performance-k6.yml      # Manual staging-only k6 template
├── django-quiz/                   # Isolated in-memory SQLite Django AI Quiz runner (9/9 PASS)
├── staging/                       # Isolated PHP 8.2 router targeting learnify_test_db ONLY
├── mobile/                        # 13 Espresso POM templates, mobile_static_audit.py, live captures
├── website/                       # Playwright TypeScript suite (298 specs across 12 files)
├── security/                      # Read-only static scanners, header/CORS checker, reports
├── performance/                   # 8 k6 scripts, SLA guard, web_bundle_audit.py, benchmarks
├── test-data/                     # Synthetic fixtures & canonical 1,200 JSON catalogs
├── test-cases/                    # Master + working Excel workbooks, builder, validator, sync tool
├── backups/                       # SHA-256 verified backups for every approved fix
├── documentation/                 # Gap analysis, defect analysis, runbook, CI guide, reports
└── README.md
```

---

## Common Commands (PowerShell)

```powershell
$py = "C:\Users\sweth\AppData\Local\Python\pythoncore-3.15-64\python.exe"

# 1. Validate Excel master workbook (strict ECMA-376 OOXML, formulas, dropdowns, IDs)
& $py testing/test-cases/validate_suite.py

# 2. Check coverage audit
& $py testing/documentation/coverage_audit.py

# 3. Compile-check all Python QA scripts
& $py -m compileall -q testing/

# 4. Run read-only static security audit
& $py testing/security/scanners/run_static_security_suite.py --repo-root . --output-dir testing/security/reports/post_batchB

# 5. Run web bundle performance audit (post-build)
& $py testing/performance/scripts/web_bundle_audit.py --dist learnify-web/dist --output testing/performance/reports/web_bundle_audit_post_batchB.json

# 6. Run isolated Django AI Quiz suite (in-memory SQLite — ZERO MySQL touch)
& 'C:\Users\sweth\Documents\django\learnify_backend\.venv_safe\Scripts\python.exe' testing/django-quiz/run_django_quiz_isolated.py

# 7. Run Playwright Chromium mock suite (start Vite preview first)
Push-Location learnify-web; npm.cmd run build; Pop-Location
# Start preview on :5173, then:
Push-Location testing/website; npx.cmd playwright test --config=config/playwright.config.ts --project=chromium; Pop-Location

# 8. Generate consolidated CI Markdown/JSON/HTML summary from latest checkpoint
& $py testing/ci/consolidate_ci_summary.py `
  --from-checkpoint testing/documentation/report_generator/output/merged_execution_results_1200_batchB_verified.json `
  --output-dir testing/documentation/report_generator/output_batchB_verified
```

---

## GitHub Actions Setup (Pending Approval to Promote)

Workflow templates live in `testing/ci/workflows/` so root `.github/` stays untouched until approved. To activate on GitHub:

1. Copy the desired backend/web workflows into `C:\xampp\htdocs\Learnify\.github\workflows\`.
2. Copy `qa-mobile-espresso.yml` into the separate **`Learnify2`** Android repository's `.github/workflows/`.
3. Configure `LEARNIFY_STAGING_BASE_URL` secret only if running manual `qa-performance-k6.yml` against an isolated staging host (never production or ngrok).
4. Trigger **`Full Regression & Master QA Report`** manually (`workflow_dispatch`) to produce:
   - Parallel jobs: `website-playwright`, `mobile-audit`, `security`, `load-and-bundle`, `backend-regression` → `consolidate`
   - 6 artifacts: `part-website`, `part-mobile`, `part-security`, `part-performance`, `part-backend`, `learnify-master-qa-reports`
   - GitHub Step Summary table matching the 1,200-case format.

---

## Known Limitations & Remaining Setup

- **Mock vs. Live Web:** All `298` Website Passes ran in Playwright Chromium **mock mode** (not live MySQL).
- **Missing Optional Tools:** `k6`, `Lighthouse`, `OWASP ZAP`, `Semgrep`, `Bandit`, `Trivy`, `MobSF`, Playwright **Firefox/WebKit** (`WEB-294/295`), and `android-24` emulator image are not installed.
- **Separate Mobile Repo:** `Learnify2` lives outside `LERANIFY-BACKEND`; Espresso execution requires placing tests inside `Learnify2` + API 24/34/36 emulators.
- **Pending Approvals:** `#13`–`#15` Android logout edits, `DEF-006`/`DEF-007`/`DEF-021` architectural hardening, `SEC-212` global Apache/PHP headers, production `CREATE INDEX` DDL, root `.github/workflows/` promotion, and `git commit`/`push`.
