# Learnify — Prioritized Defect Fixing Roadmap

**Date:** 2026-12-28  
**Mode:** Read-Only Remediation Plan — **Do NOT modify application code until user approves each phase.**  
**Source of Truth:** [Complete_Defect_Analysis.md](file:///C:/xampp/htdocs/Learnify/testing/documentation/Complete_Defect_Analysis.md) & [Defect_Priority_Matrix.csv](file:///C:/xampp/htdocs/Learnify/testing/documentation/Defect_Priority_Matrix.csv)

---

## Overview & Approval Gates

| Phase | Focus Area | Defect IDs | Approval Type |
| :---: | --- | --- | --- |
| **1** | Critical Security Containment | `DEF-004`, `DEF-005`, `UNLOG-01`, `DEF-038` (`.htaccess` subset), `DEF-037`, `DEF-007`, `DEF-021`, `DEF-006` | Separate approval (`DEF-006` & `.htaccess` touch architecture/server config) |
| **2** | High-Severity Security Hardening | `DEF-010`, `DEF-011`, `DEF-040`, `DEF-014`, `UNLOG-02`, `UNLOG-03`, `UNLOG-04`, `DEF-038` (headers/CSP/log rotation) | Grouped PRs per layer (PHP / Apache / Android) |
| **3** | Critical Functional & Crash Fixes | `DEF-001`, `DEF-023`, `DEF-003`, `DEF-002`, `DEF-008`, `DEF-013` | Pair `DEF-013` with `DEF-031`; `DEF-008` with `DEF-037` |
| **4** | High & Medium Functional Fixes | `DEF-009`, `DEF-020`, `DEF-022`, `DEF-028`, `DEF-015`, `DEF-016`, `DEF-031`, `DEF-032`, `DEF-033`, `DEF-034`, `UNLOG-05`, `DEF-024`, `DEF-039`, `UNLOG-06` | Grouped by Django / PHP / Android |
| **5** | Performance Bottlenecks | `DEF-012`, `DEF-018` (Vite bundle split & unpaginated lists), `DEF-040` (Android streaming upload), `PERF-224/236` | Pair with staging `k6` & bundle audit |
| **6** | UI & Accessibility Defects | `DEF-035`, `DEF-025`, `DEF-027`, `DEF-036` (ScrollView / DOJ focus / APK sync) | Standalone Android UI PR |
| **7** | Low-Severity & Cleanup | `DEF-019`, `DEF-017`, `DEF-026`, `DEF-029`, `DEF-030` | Low-risk polish PRs |
| **8** | Full Regression Verification | All `1,200` cases (PHP lint, Django isolated, Playwright, Android live/Espresso, static scanners, `k6` on staging) | Requires approved staging DB + tools |

---

## Phase 1 — Critical Security Defects (Immediate Containment First)

1. **Quick Webroot Containment (Bundle — Low Risk, Huge Impact):**
   - `DEF-004` (`update_admin_password.php`), `DEF-005` (`list_users.php`), `UNLOG-01` (`db_check.php`, `test_add_user.php`): remove from Apache webroot or move outside webroot / enforce CLI-only. Manually verify `list_users.php` and Git history for inline credentials (`SEC-083` discrepancy). Rotate admin password immediately.
   - `DEF-038` (**`.htaccess` subset** — *requires explicit server-config approval*): deploy root `.htaccess` (`Options -Indexes`, `ServerSignature Off`, deny `.git/`, `debug_archive/`, `php_errors.log`, `payload.json`, `Learnify.code-workspace`) and `uploads/.htaccess` (disable PHP execution).
2. **Critical Endpoint Protections:**
   - `DEF-037` (`delete_study_material.php`): enforce `POST`, verify `realpath()` stays inside `uploads/study_materials/`.
   - `DEF-007` (`reset_password.php` + `ForgotPasswordActivity.java`): immediately disable unverified reset (matching Web `ResetPasswordPage.tsx`) until OTP/signed token flow is implemented.
   - `DEF-021` (Django `settings.py` + `quiz/views.py`): move `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, and DB credentials to env vars; add DRF `permission_classes` + shared secret between PHP and Django + throttling. *(Separate approval: coordinate header with `start_quiz.php`/`submit_quiz.php`.)*
   - **`DEF-006` (Architectural Auth/RBAC/CSRF Foundation — *Major Separate Approval*):** design and roll out signed HttpOnly session cookie or JWT middleware across all 50 PHP endpoints, enforce role (`Admin`/`Staff`/`Student`) + ownership checks, and add CSRF tokens for form/cookie mutations. **Fixing `DEF-006` resolves 50/201 (24.9%) failed cases in one coordinated milestone.**

## Phase 2 — High-Severity Security Defects

- **Bundle A — Login Hardening (`DEF-010`):** remove `debug=true` / `db_pw_preview` / `?debug=1` / error_log hash prefixes; verify bcrypt migration then drop MD5/plaintext fallback; enforce `POST`, `is_string()`, max password length (`<=4 KB`), rate limit / lockout; remove `req.setDebug(true)` in `LoginActivity.java:53`.
- **Bundle B — Upload Safety (`DEF-011` + `DEF-040` PHP half):** check `UPLOAD_ERR_OK`, `%PDF-` magic bytes + `finfo_file`, max size cap (`10 MB`), `bin2hex(random_bytes(16)).pdf`, `unlink()` on DB insert failure.
- **Bundle C — HTTP Method & Secrets Hygiene:** `DEF-014` (remove `INSERT` from `get_my_class.php`, restrict `add_student_class_mapping.php` to Admin `POST`), `UNLOG-02` (`config.php` env vars), `UNLOG-04` (sanitize Django error pass-through in `start_quiz.php`/`submit_quiz.php`).
- **Bundle D — Security Headers & Log Rotation (`DEF-038` remainder):** emit `HSTS`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy` in `.htaccess`/bootstrap; add CSP in `learnify-web/index.html`; configure log rotation for `php_errors.log`.
- **Bundle E — Android Manifest Transport & Backup (`UNLOG-03`):** set `android:allowBackup="false"`, disable global `cleartextTrafficPermitted` (debug flavor override only for local LAN dev).

## Phase 3 — Critical Functional & Crash Defects

- `DEF-001` (`AdminProfileActivity` manifest entry + layout XML) — fixes live fatal crash.
- `DEF-023` (`AiQuizActivity.java:65` `isFinishing() || isDestroyed()` guard + cancel Retrofit call in `onDestroy()`) — fixes live fatal crash.
- `DEF-003` (`get_my_subjects.php:94` uncomment `if`, set `display_errors=0`) — instant `php -l` fix restoring Student My Subjects.
- `DEF-002` (`ApiClient.java:20` remove 9 leading spaces; move base URL to `BuildConfig`).
- `DEF-008` (hide `deleteButton` for Students in `StudyMaterialAdapter` + filter by `class_name`). *Pair with `DEF-037`.*
- `DEF-013` (`submit_attendance.php` scoped `DELETE`, Staff-role check, date validity, student dedup). *Pair with `DEF-031` so Android stops sending `class_name=""`.*

## Phase 4 — High & Medium Functional Defects

- **Quiz Bridge & Django Bundle (`DEF-009`, `DEF-020`, `DEF-022`):** replace relative `curl_init()` with direct shared DB insert helper; fix `_generate_for()` tuple return (`<5` questions → HTTP 400); add duplicate-`quiz_id` idempotency / HTTP 409 handling.
- **PHP Validation & Hygiene (`DEF-034`, `UNLOG-05`, `DEF-018` PHP half):** enforce `total > 0`, `0 <= pending <= total`, min password length (`>=8`), enum allowlists (`Event`/`Holiday`, `Student`/`Staff`/`Both`), quiz score bounds, chat max length (`4000`), block deleting last Admin; restrict CORS `*` to explicit origin allowlist, sanitize raw `$stmt->error`, remove `?debug` & raw message logging, emit `Content-Type: application/json` in shared bootstrap.
- **Student/Staff Android Flows (`DEF-028`, `DEF-015`, `DEF-016`, `DEF-031`, `DEF-032`, `DEF-033`, `DEF-024`):** fix `get_my_class.php` HTTP 500 + remove hardcoded placeholders; add `SessionManager.logout()` clearing `learnify_prefs`; replace `created_by=1`, `staff_id=0`, `DEFAULT_DATE="2024-05-21"`, dummy `userRole="student"`; fix `StaffProfile` `nav_staff_chat` & Logout button; wire/hide `ManageUserAdapter` Edit/Delete buttons (after `DEF-006`).
- **Android Build & MASVS Hardening (`DEF-039`, `UNLOG-06`):** *separate release-signing approval* — `EncryptedSharedPreferences`, `CertificatePinner` (prod), `FLAG_SECURE`, `filterTouchesWhenObscured`, `isMinifyEnabled=true` + ProGuard rules, external release `signingConfigs`, remove unused `firebase-firestore`, `ScoreActivity` bounds check, gate URL logging on `BuildConfig.DEBUG`, CVE check for `Retrofit 2.9.0` / `OkHttp 4.11.0`.

## Phase 5 — Performance Bottlenecks

- `DEF-012`: move `SHOW COLUMNS` / `ALTER TABLE` out of `get_messages.php` and `send_message.php`; add cursor pagination (`after_id`, `LIMIT`).
- `DEF-018` (React bundle): add `React.lazy()` route code-splitting + Vite `manualChunks` (`lucide-react`/vendors) to drop `515.96 KB` JS chunk well below `500 KB`.
- `DEF-040` (Android upload): stream PDF via OkHttp `RequestBody` instead of `toByteArray()`.
- `PERF-224` / `PERF-236`: verify log rotation prevents unbounded `php_errors.log` growth.
- Also schedule `submit_attendance.php` N+1 lookup optimization alongside `DEF-013`, and add pagination to the 21 unpaginated `get_*.php` endpoints before scaling.

## Phase 6 — UI & Accessibility Defects

- `DEF-035`: add `android:contentDescription` (or `importantForAccessibility="no"`) across the `59/71` layout XML elements.
- `DEF-025`: update `EventsHolidaysActivity` month header dynamically + wire prev/next arrows.
- `DEF-027`: populate Student Dashboard greeting name, real subject count, and AI Quiz icon.
- `DEF-036`: wrap `activity_login.xml` in `ScrollView`, set `focusable="false"` on DOJ `EditText`s, rebuild APK cleanly from Git source to eliminate `SubscriptionActivity` binary drift.

## Phase 7 — Low-Severity & Cleanup

- `DEF-019` (`WEB-026`): preserve validated same-role `location.state.from` in `LoginRoute()` (`learnify-web/src/App.tsx:86-89`).
- `DEF-017`: remove empty `SignUpActivity.java`, decide on Subscription screen, add optional quiz timer & percentage remarks.
- `DEF-026`: Material chip `ColorStateList` + vertical `DatePicker`/`TimePicker` layout in `AnnouncementsActivity`.
- `DEF-029`: Community Chat avatar drawable + chip scope alignment.
- `DEF-030`: implement or hide `StudentProfileActivity` `imgSettings` TODO stub + AI Quiz icon.

## Phase 8 — Regression & Exit Criteria

1. `php -l` passes **50/50** root PHP files (`0` parse errors).
2. `testing/django-quiz/run_django_quiz_isolated.py` passes **9/9** (`DEF-020` + `DEF-022` closed).
3. Playwright Chromium mock suite passes **298/298** (`DEF-019` closed).
4. `web_bundle_audit.py` reports largest JS chunk **`< 500 KB`**.
5. Re-run static security & Android manifest/audit scanners (`0` Critical findings).
6. Re-install clean QA APK on `vivo V2141` and retest all `26` failed `MOB-*` cases + `DEF-023` crash scenario.
7. Execute unlocked staging tests from [Blocked_Test_Execution_Roadmap.md](file:///C:/xampp/htdocs/Learnify/testing/documentation/Blocked_Test_Execution_Roadmap.md) and regenerate Excel working copy + consolidated HTML/JSON/JUnit/CSV reports.

---

## Suggested Fixes to Batch Together vs. Require Separate Approval

- **Batch Safely (Independent Low-Risk):** `DEF-003` · `DEF-019` · `DEF-018` (Vite split) · `DEF-035` · `DEF-025`/`DEF-027`/`DEF-036`.
- **Batch Together (Shared Files):** (`DEF-004`, `DEF-005`, `UNLOG-01`) · (`DEF-011`, `DEF-037`, `DEF-040`, `DEF-008`) · (`DEF-009`, `DEF-020`, `DEF-022`) · (`DEF-013`, `DEF-031`) · (`DEF-016`, `DEF-032`, `DEF-033`) · (`DEF-015`, `DEF-039`, `UNLOG-03`, `UNLOG-06`).
- **Require Explicit Separate Approval Before Editing:** `DEF-006` (PHP auth/JWT/RBAC architecture), `DEF-038` (root `.htaccess` / Apache / `uploads/.htaccess`), `DEF-021` (Django production settings + shared auth header), `UNLOG-02` (`config.php` env vars), `DEF-007` (email/OTP provider choice), `DEF-039` (Android release keystore/signing).
