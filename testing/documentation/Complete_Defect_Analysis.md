# Learnify — Complete Read-Only Defect Analysis (201 Failed Test Cases)

**Date:** 2026-12-28  
**Mode:** Strictly Read-Only Analysis (zero application source, DB, server config, Git, or master Excel modifications)  
**Baseline:** `Complete_Software_Testing_Suite_LIVE_ANDROID_WORKING.xlsx` (`1,200` total: `487` Passed, **`201` Failed**, `510` Blocked, `2` Skipped, `0` Not Executed)  
**Cross-Check:** `0` workbook-vs-merged-JSON mismatches · `0` missing `testing/` evidence references across all `201` Failed rows · **`201 / 201` Failed IDs uniquely mapped** in `Defect_Priority_Matrix.csv` (`0` missing, `0` double-counted).

---

## 1. Executive Summary

| Metric | Count | Breakdown / Notes |
| --- | :---: | --- |
| **Total Failed Test Cases** | **201** | Mobile: `26` · Website: `1` · Security: `167` · Performance: `7` |
| **Existing Tracked Defects (`DEF-001`–`DEF-040`)** | **40** | `12` Critical · `11` High · `11` Medium · `6` Low |
| **Unassigned-in-Log Failed Groups (`UNLOG-01`–`UNLOG-06`)** | **6** | `0` Critical · `4` High · `2` Medium · `0` Low (strictly from verified `Failed` rows that carried `defs=NONE`) |
| **Total Unique Defect Groups in Matrix** | **46** | **`12` Critical · `15` High · `13` Medium · `6` Low** |
| **Top Single Root-Cause Amplifier** | `DEF-006` | Accounts for **50 / 201 (24.9%)** of all failed test cases (zero PHP auth/session/JWT/RBAC/CSRF) |
| **Second Largest Amplifier** | `DEF-038` | Accounts for **15 / 201 (7.5%)** (missing root `.htaccess` & `uploads/.htaccess`, missing security headers, no log rotation) |
| **Third Largest Amplifier** | `DEF-018` | Accounts for **20 / 201 (10.0%)** (wildcard CORS, raw DB error leakage, unpaginated lists, `515.96 KB` Vite JS chunk) |

---

## 2. Failure Distribution by Suite & Verification Mode

| Suite | Failed Count | Live Runtime / Mock Failures | Static Source / Config Failures |
| --- | :---: | :---: | :---: |
| **Mobile (`MOB-*`)** | **26** | `19` (physical `vivo V2141`, Android 14) | `7` (`MOB-022, 032, 033, 106, 166, 296, 299`) |
| **Website (`WEB-*`)** | **1** | `1` (`WEB-026`, Playwright Chromium mock mode) | `0` |
| **Security (`SEC-*`)** | **167** | `0` (dynamic exploits prohibited on live app) | `167` (PHP, Django, React, Android, `.htaccess` audits) |
| **Performance (`PERF-*`)** | **7** | `0` (`k6`/load prohibited on live app) | `7` (Vite `dist/`, `App.tsx`, `php_errors.log`, `submit_quiz.php`, `UploadMaterialActivity.java`) |
| **TOTAL** | **201** | **20** | **181** |

---

## 3. Canonical Defect Summary — All 46 Rows (`DEF-001`–`DEF-040` + `UNLOG-01`–`UNLOG-06`)

### 3.1 Critical Severity (`12` Defects)

| ID | Layer | Failed IDs (Count) | Title & Verified Root Cause | Status |
| --- | --- | :---: | --- | --- |
| `DEF-006` | PHP | **50** (`SEC-017,035,037–069,071–078,080,192,213–215,294,296`) | Zero server-side auth, JWT/session, RBAC, or CSRF across 50/50 PHP files | Confirmed (Static) |
| `DEF-007` | PHP/Android/Web | **14** (`MOB-050,SEC-109–114,117–121,123,264`) | Email-only password reset (no OTP/token/rate-limit/complexity/POST check); Android-vs-Web parity gap | Confirmed (Live + Static) |
| `DEF-008` | Android/PHP | **4** (`MOB-232,239,SEC-079,257`) | Students view all classes' materials & see clickable Delete buttons; `delete_study_material.php` lacks RBAC | Confirmed (Live + Static) |
| `DEF-013` | PHP | **4** (`SEC-277–280`) | `submit_attendance.php` `DELETE`-before-`INSERT` wipes full date when `class_name` empty; missing staff/date/dup checks | Confirmed (Static) |
| `DEF-037` | PHP | **3** (`SEC-196–198`) | `delete_study_material.php:36` calls `@unlink($file_path)` with no `realpath()` guard or POST check | Confirmed (Static) |
| `DEF-001` | Android | **3** (`MOB-071,072,SEC-260`) | `AdminProfileActivity` missing from `AndroidManifest.xml` (fatal crash live at `00:39:20`) + empty layout XML | Confirmed (Live Crash) |
| `DEF-021` | Django | **3** (`SEC-174–176`) | `DEBUG=True`, wildcard `ALLOWED_HOSTS`, hardcoded `SECRET_KEY`/DB creds, zero DRF permissions | Confirmed (Static — verify DB user) |
| `DEF-004` | PHP | **2** (`SEC-081,102`) | Unauthenticated `update_admin_password.php` in webroot returning `test_password` | Confirmed (Static) |
| `DEF-003` | PHP | **2** (`MOB-225,SEC-225`) | `get_my_subjects.php:94,129` commented-out `if` (fatal parse error) + `display_errors=1` | Confirmed (Live + `php -l`) |
| `DEF-002` | Android | **2** (`MOB-022,SEC-253`) | `ApiClient.java:20` has 9 leading spaces + hardcoded ephemeral ngrok URL | Confirmed (Static) |
| `DEF-005` | PHP | **1** (`SEC-082`) | Unauthenticated `list_users.php` `SELECT * FROM users` HTML dump in webroot *(re-check `SEC-083`)* | Confirmed (Static — manual re-check) |
| `DEF-023` | Android | **0** *(logcat note on `MOB-260/262`)* | `AiQuizActivity.java:65` fatal `WindowManager$BadTokenException` on background exit | Confirmed (Live Crash in Logcat) |

### 3.2 High Severity (`15` Defects)

| ID | Layer | Failed IDs (Count) | Title | Status |
| --- | --- | :---: | --- | --- |
| `DEF-038` | Apache/PHP/Web | **15** (`SEC-087–090,099,101,189,207–211,241,PERF-224,236`) | Missing root `.htaccess` & `uploads/.htaccess` + missing HSTS/CSP/XFO/XCTO/Referrer-Policy + no log rotation | Confirmed (Static) |
| `DEF-010` | PHP/Android | **13** (`SEC-001–003,005–006,011–012,016,018,021,023,034,263`) | `login.php` `debug=true` leak/enumeration, legacy MD5/plain fallback, no rate limit/lockout/POST/type checks | Confirmed (Static) |
| `DEF-015` | Android | **7** (`MOB-032–034,218,SEC-033,258,259`) | Logout skips clearing `learnify_prefs` on all 3 dashboards + dummy `userRole="student"` | Confirmed (Live + Static) |
| `DEF-040` | PHP/Android | **5** (`SEC-183,187,193,195,PERF-177`) | Upload lacks size cap, `UPLOAD_ERR_OK`, collision-safe name, orphan unlink; Android `toByteArray()` OOM risk | Confirmed (Static) |
| `UNLOG-03` | Android | **4** (`MOB-299,SEC-245–247`) | `allowBackup="true"` (empty rules) + global `cleartextTrafficPermitted="true"` | Confirmed (Static — unassigned) |
| `DEF-014` | PHP | **3** (`SEC-070,216,281`) | HTTP GET endpoints execute `INSERT INTO student_classes` | Confirmed (Static) |
| `DEF-011` | PHP | **2** (`SEC-179,180`) | `upload_study_material.php` checks `.pdf` extension only (no magic bytes) | Confirmed (Static) |
| `DEF-012` | PHP | **2** (`SEC-282,283`) | `get_messages.php`/`send_message.php` run 2× `SHOW COLUMNS` + `ALTER TABLE` per request | Confirmed (Static) |
| `DEF-009` | PHP | **2** (`SEC-172,PERF-195`) | `submit_quiz.php:112,143` relative `curl_init()` URLs fail silently | Confirmed (Static) |
| `DEF-028` | PHP/Android | **2** (`MOB-221,224`) | `get_my_class.php` returned live HTTP 500 (0 B) + hardcoded placeholders remained | Confirmed (Live + Static) |
| `UNLOG-01` | PHP | **2** (`SEC-084,085`) | Exposed `db_check.php` & `test_add_user.php` in Apache webroot | Confirmed (Static — unassigned) |
| `DEF-022` | Django/PHP | **1** (`SEC-295`) | Duplicate quiz submit crashes with `IntegrityError` (HTTP 500); lacks 409/idempotency | Confirmed (Isolated Django + Static) |
| `UNLOG-02` | PHP | **1** (`SEC-094`) | `config.php` uses literal DB values instead of env vars *(gitignored per `SEC-093`)* | Confirmed (Static — unassigned) |
| `UNLOG-04` | PHP | **1** (`SEC-173`) | `start_quiz.php`/`submit_quiz.php` echo raw Django response on non-200 HTTP | Confirmed (Static — unassigned) |
| `DEF-020` | Django | **0** *(isolated Django note on `WEB-269`)* | `GenerateQuizAPIView._generate_for()` returns `Response` instead of `(None, Response)` tuple | Confirmed (Isolated Django Suite) |

### 3.3 Medium Severity (`13` Defects) & Low Severity (`6` Defects)

- **Medium (`13`):** `DEF-018` (**20** failed IDs: CORS `*`, raw DB error leakage, `515.96 KB` Vite bundle), `DEF-039` (**7**: Android MASVS hardening gaps), `DEF-016` (**6**: hardcoded `created_by=1`, `staff_id=0`, `DEFAULT_DATE="2024-05-21"`), `UNLOG-05` (**6**: `SEC-024,291–293,297,299` input/business-logic validation gaps), `DEF-034` (**4**: negative/`pending > total` fees), `DEF-033` (**2**: StaffProfile `nav_staff_chat`/logout), `UNLOG-06` (**2**: `SEC-244,255` `isMinifyEnabled=false` + URL logs), `DEF-024` (**1**: dead Edit/Delete buttons), `DEF-035` (**1**: 59/71 icons missing `contentDescription`), plus overlapping/log-noted `DEF-025`, `DEF-027`, `DEF-031`, `DEF-032`.
- **Low (`6`):** `DEF-019` (**1**: `WEB-026` deep-link redirect), `DEF-017` (**1**: `SEC-275` empty `SignUpActivity.java`), `DEF-030` (**1**: `MOB-252` `imgSettings` TODO stub), `DEF-036` (**1**: `MOB-055` APK-vs-disk mismatch + Login ScrollView + 2-tap DOJ), plus live UI polish notes `DEF-026` and `DEF-029`.

*(Full per-row Root Cause, Impact, Recommended Fix, Dependencies, and Retesting Requirements live in [Defect_Priority_Matrix.csv](file:///C:/xampp/htdocs/Learnify/testing/documentation/Defect_Priority_Matrix.csv).)*

---

## 4. Duplicate, Overlapping & Mis-Tagged Defect Reconciliation

Auditing all `201` failed rows against `Defect_Log_From_Inspection.md` revealed **7 documentation overlaps / cross-reference mismatches** (documented here read-only — original logs untouched):

1. **`MOB-299` mis-tagged as `DEF-036 / SEC-249,250`:** Actual issue is `allowBackup="true"` + global cleartext traffic — identical to `SEC-245`, `SEC-246`, `SEC-247` (**`UNLOG-03`**), *not* `DEF-036` (Login ScrollView / DatePicker / Subscription mismatch).
2. **`DEF-001` listed `SEC-261` instead of `SEC-260`:** `SEC-260` is missing `AdminProfileActivity` manifest declaration; `SEC-261` is hardcoded `created_by=1` (`DEF-016`).
3. **`DEF-008` listed `SEC-258` instead of `SEC-257`:** `SEC-257` is Student `deleteButton` visibility; `SEC-258` is `StudentDashboardActivity` dummy `userRole="student"` (`DEF-015`).
4. **`DEF-016` overlaps `DEF-031`, `DEF-032`, `DEF-033`:** `DEF-016` initially bundled four hardcoded Android items that later received screen-specific IDs.
5. **`DEF-018` overlaps `DEF-038` on `php_errors.log` (`PERF-224`):** Keep `DEF-038` owning Apache `.htaccess`/security headers/log rotation and `DEF-018` owning PHP CORS/error leakage + Vite bundle splitting.
6. **`DEF-005` vs `SEC-083` discrepancy (Needs manual re-check):** `Defect_Log_From_Inspection.md` noted inline DB credentials in `list_users.php`, whereas regex check `SEC-083` returned `Passed`. Manually inspect `list_users.php` and Git history before closing `DEF-005`.
7. **Isolated/Logcat defects not in the 201 Failed Excel rows:** `DEF-020` (isolated Django), `DEF-023` (logcat `BadTokenException` on `AiQuizActivity`), `DEF-025`, `DEF-026`, `DEF-027`, and `DEF-029` are genuine defects documented during live/isolated runs whose corresponding Excel IDs were either blocked (`MOB-262`) or noted outside the Failed status column.

---

## 5. Application Defects vs. Environment / Limitation Classification

- **Genuine Application / Security / Config Defects:** All **`201`** Failed test cases reflect real source, config, manifest, build, or live runtime defects. Zero Failed verdicts were caused by test-script bugs or network outages.
- **Environment / Build-Drift Note:** `MOB-055` (`DEF-036`) flagged a discrepancy between the **installed APK** on `vivo V2141` (`btnSkipForNow` returned to `LoginActivity`) and the **local source file** (`SubscriptionActivity.java`, 13 lines with no handler) — indicates the phone runs an older/different build than disk source.
- **Environment / Tooling Limitations (Not Defects):** The **`510` Blocked** and **`2` Skipped** cases reflect missing isolated staging DB/mock proxy, stopped Django server (`8000`), absent `k6`/Lighthouse/Profiler/Firefox/WebKit, and read-only safety boundaries — tracked separately in [Blocked_Test_Execution_Roadmap.md](file:///C:/xampp/htdocs/Learnify/testing/documentation/Blocked_Test_Execution_Roadmap.md).

---

## 6. Evidence Quality Audit

- **Missing `testing/` evidence references:** **`0 / 201`**.
- **Screenshot caveat (transparently disclosed earlier):** `MOB-013`, `MOB-041`, `MOB-087`, and `MOB-089` (all **Passed**, not Failed) had `0 B` PNGs during toast animations and rely on verified UI XML + `topResumedActivity` logs.
- **All 201 Failed rows** have valid PNG/Logcat/XML/JSON/source-line evidence (`19` live Android + `1` Playwright mock + `181` read-only static source/config/bundle checks).
