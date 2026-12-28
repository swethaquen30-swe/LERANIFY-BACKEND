# Learnify 1,200-Case Master Testing Execution Report (Final Retest Baseline)

**Generated:** 2026-12-28
**Active Working Workbook:** `testing/test-cases/Complete_Software_Testing_Suite_FINAL_RETEST_WORKING.xlsx` (`177,468 B`, `zip_bad=None`, `0 inlineStr`, 5 sheets, 1,200 rows)
**Consolidated Reports:** `testing/documentation/report_generator/output_final_retest/` (`HTML`, `JSON`, `JUnit XML`, `CSV`)
**Merged Execution Source:** `testing/documentation/report_generator/output/merged_execution_results_final_retest.json`

---

## 1. Executive Summary — Exact 1,200-Case Status

| Suite | Total | Passed | Failed | Blocked | Skipped | Not Executed | Pass % (of 300) | Execution Mode Breakdown |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Mobile (`MOB-001`–`300`)** | 300 | **144** | 24 | 132 | 0 | 0 | 48.00% | Live-device (`vivo V2141`, Android 14) + static source audit + Batch 9 retests (`MOB-071`, `MOB-072`, `MOB-255`, `MOB-261`) |
| **Website (`WEB-001`–`300`)** | 300 | **297** | 1 | 0 | 2 | 0 | 99.00% | **Playwright Chromium mock mode** (NOT live MySQL); `WEB-026`/`DEF-019` Failed; `WEB-294/295` Skipped (no Firefox/WebKit) |
| **Security (`SEC-001`–`300`)** | 300 | **64** | 157 | 79 | 0 | 0 | 21.33% | Static audit + Phase 1 live HTTP retests (20 probes) + `quiz_ai.py` read-only CLI checks + `SEC-260` (`DEF-001`) retest |
| **Performance (`PERF-001`–`300`)** | 300 | **21** | 15 | 264 | 0 | 0 | 7.00% | Static audit + Batch 10B single-user GET baselines & MySQL `EXPLAIN` (`DB_UNCHANGED=True`) + Batch 10C Android `meminfo`/APK/ANR & `quiz_ai.py` timing |
| **TOTAL** | **1,200** | **526** | **197** | **475** | **2** | **0** | **43.83%** | **0 regressions from prior `Passed` cases** |

> **Honesty Note:** All 1,200 IDs are dispositioned (`0 Not Executed`), **not** 100% passed or 100% live-verified. Website results reflect Playwright Chromium **mock mode**. Remaining **475 Blocked** and **2 Skipped** cases genuinely require isolated infrastructure, missing CLIs, or explicit write approvals (listed in Section 5).

### Delta vs. Prior Baseline (`MOBILE_RETEST_WORKING.xlsx`)
- **Passed:** `491` → **`526`** (`+35`)
- **Failed:** `199` → **`197`** (`-2` net: `15` fixed & retested to Passed, `13` newly confirmed defects)
- **Blocked:** `508` → **`475`** (`-33` unblocked and genuinely executed)
- **Skipped:** `2` → `2`
- **Not Executed:** `0` → `0`

---

## 2. Batch 10 Read-Only Execution Evidence

### Batch 10A — Live Apache HTTP Security Retest (`20` probes, `17 P / 3 F`)
File: `testing/security/reports/batch10_live_http_retest.json` (strictly `GET`/`HEAD`/`OPTIONS` against `http://127.0.0.1/Learnify/`).
- **Retested Phase 1 Fixes (`Failed` → `Passed`):** `SEC-081`, `SEC-102`, `SEC-082`, `SEC-084`, `SEC-085`, `SEC-087`, `SEC-088`, `SEC-089`, `SEC-090`, `SEC-099`, `SEC-101`, `SEC-189`, `SEC-241` (`HTTP 403`), `SEC-198` (`HTTP 405` on `GET /delete_study_material.php`).
- **Additional Verified Passes (`Blocked` → `Passed`):** `SEC-091` (`.learnify-web-pre-migration.zip` → `HTTP 404`), `SEC-190` (PDF `X-Content-Type-Options: nosniff`), `SEC-240` (`get_latest_quiz_result.php?student_id=999999` returned `HTTP 500` with empty body — zero stack trace/SQL/path leaked).
- **Newly Confirmed Failures (`Blocked` → `Failed`):**
  - `SEC-191`: PDF download lacks `Content-Disposition: attachment`.
  - `SEC-206`: `OPTIONS /get_events.php` returned `Access-Control-Allow-Origin: *` (`ACAM: GET, POST, PUT, DELETE, ...`).
  - `SEC-212`: `HEAD /ping.php` exposed `Server: Apache/2.4.58 (Win64) OpenSSL/3.1.3 PHP/8.2.12` and `X-Powered-By`.

### Batch 10B — Single-User Latency Baselines & MySQL `EXPLAIN` (`20` verdicts, `11 P / 8 F / 1 B`)
File: `testing/performance/reports/batch10_ro_perf_and_explain.json` (**`DB_UNCHANGED=True`** across all 10 checked tables).
- **Single-user sequential GET baselines (`n=5`, zero load):**
  - `PERF-001` (`ping.php`): p50=`17.44ms`, p95=`67.49ms`, 0 errors — **Passed**.
  - `PERF-009` (`get_user_profile.php?user_id=999999`): p50=`32.24ms`, p95=`44.07ms` — **Passed**.
  - `PERF-013` (`get_staff_profile.php?user_id=999999`): p50=`5.34ms`, p95=`38.24ms` — **Passed**.
  - `PERF-017` (`get_total_students.php`): p50=`33.51ms`, p95=`35.16ms` — **Passed**.
  - `PERF-021` (`get_total_staff.php`): p50=`18.67ms`, p95=`33.09ms` — **Passed**.
  - `PERF-025` (`get_total_events.php`): p50=`29.73ms`, p95=`81.42ms` — **Passed**.
  - `PERF-029` (`get_overall_attendance.php`): p50=`27.54ms`, p95=`34.60ms` — **Passed**.
  - `PERF-033` (Dashboard fan-out): `get_admin_dashboard_stats.php` p50=`48.52ms` vs 7-call sequential burst=`330.68ms` (**6.8× faster**) — **Passed**.
  - `PERF-245` (`learnify-web/dist/index.html`): p50=`18.51ms`, p95=`42.79ms`, `517 B` — **Passed**.
- **Read-only MySQL `EXPLAIN SELECT` (`PERF-287`–`297`):**
  - **Passed (`2`):** `PERF-287` (`users.email` unique `const` lookup — `no matching row in const table`), `PERF-291` (`attendance.student_id` indexed `ref` scan, `key=student_id`, `rows=1`).
  - **Failed — Full Table Scans (`8`):** `PERF-288` (`users`, `rows=15`), `PERF-289` (`users`, `rows=15`), `PERF-290` (`attendance`, `rows=14`), `PERF-292` (`community_messages`, `rows=19`), `PERF-293` (`study_materials`, `rows=5`), `PERF-294` (`announcements`, `rows=7`), `PERF-296` (`fees`, `rows=1`), `PERF-297` (`subjects`, `rows=6`) — all `type=ALL`, `key=None`.
  - **Blocked (`1`):** `PERF-295` (`quiz_attempts` table does not exist in `learnify_db` — legacy PHP table mismatch causing `get_latest_quiz_result.php` HTTP 500).

### Batch 10C — Read-Only `quiz_ai.py`, `SEC-260`, & Android Device Metrics (`9` verdicts, `7 P / 2 F`)
Files: `testing/security/reports/batch10c_quizai_sec.json`, `testing/performance/reports/batch10c_android_and_quizai.json`.
- `SEC-163` (**Passed**): `quiz_ai.py` rejected `--help` (`54.24ms`) and `-c` (`72.91ms`) with exit 1 (`Invalid subject selected`).
- `SEC-164` (**Passed**): `SUBJECT_MAP` allowlist rejected `../../etc/passwd` (`54.30ms`) and `physics;whoami` with exit 1.
- `SEC-165` (**Failed** — defense-in-depth): No CSV formula-prefix sanitization in `quiz_ai.py` (`0` of `15,000` current CSV cells across 10 files start with `=`, `+`, `-`, `@`; outputs JSON).
- `SEC-166` (**Failed**): `C:\learnify_ai\quiz_ai.py:61` returns `f"Dataset not found: {dataset_file}"`, exposing full absolute filesystem path.
- `SEC-260` (**Passed**): Retested after approved `DEF-001` manifest fix; live-verified 9/9 PASS on `vivo V2141`.
- `PERF-185` (**Passed**): All 10 CSV datasets parsed in `67.35ms` total; `10/10` subjects invoked cleanly (`class 10`, `easy`).
- `PERF-282` (**Passed**): Live `vivo V2141` `dumpsys meminfo` (`PID 12704`): `TOTAL PSS=122,268 KB (119.4 MB)`, `TOTAL RSS=197,136 KB (192.5 MB)`, Java Heap `14.0 MB`, Native Heap `12.9 MB`, Graphics `44.5 MB`; normal historical PSS `62–165 MB`.
- `PERF-283` (**Passed** — debug APK measured): `app-debug.apk` = `10,873,709 B` (`10.37 MB`); release/minified build comparison pending release signing approval.
- `PERF-285` (**Passed**): `dumpsys activity exit-info` across 16 exits (`2026-12-26` to `2026-12-28`): **`0` ANR exits** (11 user-requested force-stops/remove-task, 5 prior app-crash exceptions tracked under `DEF-001`/`DEF-023`).

---

## 3. Protection & Integrity Verification

| Check | Status |
|---|---|
| Master workbook `Complete_Software_Testing_Suite.xlsx` | **UNTOUCHED** (`149,139 B`) |
| Baseline working workbook `Complete_Software_Testing_Suite_LIVE_ANDROID_WORKING.xlsx` | **UNTOUCHED** (`174,884 B`) |
| Batch 9 mobile retest workbook `Complete_Software_Testing_Suite_MOBILE_RETEST_WORKING.xlsx` | **UNTOUCHED** (`175,179 B`) |
| Final working workbook `Complete_Software_Testing_Suite_FINAL_RETEST_WORKING.xlsx` | **VALID** (`177,468 B`, `zip_bad=None`, `0 inlineStr`, 5 sheets, 1,200 rows) |
| Production MySQL `learnify_db` | **UNCHANGED** (`DB_UNCHANGED=True` across all 10 tables; Django stopped) |
| Source code edits during Batch 10 testing | **NONE** (`git status` shows only prior approved Phase 1 edits) |
| Git commits / pushes / branch changes | **NONE** |

---

## 4. Major Open Defects Requiring Separate Approval Before Fixing

1. **Critical/High Security:** `DEF-006` (zero PHP auth/JWT/RBAC/CSRF across endpoints), `DEF-007` (`reset_password.php`), `DEF-013` (`submit_attendance.php`), `DEF-021` (Django security findings), `SEC-206` (wildcard CORS `ACAO: *`), `SEC-212` (Apache/PHP version headers), `SEC-191` (no `Content-Disposition: attachment` on PDFs), `SEC-166` (`quiz_ai.py:61` path leak), `SEC-165` (missing formula sanitizer).
2. **Functional / Crash:** `DEF-003` (`get_my_subjects.php:129` PHP syntax error), `DEF-023` (`AiQuizActivity` `BadTokenException` on async dialog), `DEF-019` (`WEB-026`), `PERF-295` (`get_latest_quiz_result.php` queries nonexistent `quiz_attempts` table → HTTP 500).
3. **Database Performance:** Missing indexes on `users(role)`, `users(role, class_name)`, `attendance(class_name, attendance_date)`, `community_messages`, `study_materials(class_name, subject)`, `announcements(send_to, created_at)`, `fees(status)`, `subjects(class_name)` (`PERF-288,289,290,292,293,294,296,297`).

---

## 5. Prerequisites to Unblock Remaining 475 Blocked & 2 Skipped Cases

- **Isolated `learnify_test_db` + staging PHP/Django instance:** Required for CRUD writes, SQLi/BOLA dynamic probing, CSRF/auth bypass verification, and AI Quiz submission tests.
- **`MockWebServer` + Android API 24/36 emulators:** Required for fault injection (`HTTP 500/404`, timeout, malformed JSON) and multi-API-level regression.
- **Load/Security CLIs (not installed):** `k6` (load/stress/spike/soak), Lighthouse (Web Vitals), `semgrep`/`bandit`/`zap`.
- **Playwright Firefox & WebKit browsers:** Required for `WEB-294` and `WEB-295` (`2 Skipped`).
- **Release Android keystore & Android Profiler:** Required for minified APK size comparison and full multi-role profiling trace.
