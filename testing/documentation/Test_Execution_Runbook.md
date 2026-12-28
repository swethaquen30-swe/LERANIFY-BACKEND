# Test Execution Runbook

## 1. Zero-Install Static & Excel Commands (Ready Today)

```powershell
$py = "C:\Users\sweth\AppData\Local\Python\pythoncore-3.15-64\python.exe"

# Validate master Excel workbook & all 1,200 unique cases
& $py testing/test-cases/validate_suite.py

# Run unified read-only static security audit (zero HTTP, zero DB)
& $py testing/security/scanners/run_static_security_suite.py --repo-root . --output-dir testing/security/reports

# Run read-only Android static audit & POM view-ID alignment check
& $py testing/mobile/tests/mobile_static_audit.py

# Run read-only Vite dist/ bundle audit (if dist/ exists)
& $py testing/performance/scripts/web_bundle_audit.py

# Refresh coverage stats & consolidated reports (ingesting generated evidence)
& $py testing/documentation/coverage_audit.py
& $py testing/documentation/report_generator/generate_reports.py --from-suite --ingest
```

## 2. Syncing Results to a Working Excel Workbook (Protects Master)

```powershell
& $py testing/test-cases/sync_results_to_excel.py `
  --results <normalized_results.json> `
  --output testing/test-cases/Complete_Software_Testing_Suite_RESULTS.xlsx
```

`sync_results_to_excel.py` **refuses** to overwrite `Complete_Software_Testing_Suite.xlsx`.

## 3. Requires Later Dependency Installs / Environment Setup (Do Not Run Until Approved)
- **Website (Playwright):** Install `@playwright/test` + Chromium inside `testing/website/`, start `learnify-web` preview server, run `npm test -- --project=chromium` with `ALLOW_STAGING_WRITES=false`.
- **Performance (k6):** Install `k6`, provision isolated staging DB, set `PERF_TARGET_ENV=staging` and `PERF_BASE_URL=<staging>`, invoke `run_perf_guard.py --scenario baseline_api.js`, then `parse_k6_summary.py`.
- **Mobile (Espresso):** Set `JAVA_HOME` & `ANDROID_HOME`, create AVD (or attach USB phone), run existing `Learnify2` tests via Gradle/ADB.
