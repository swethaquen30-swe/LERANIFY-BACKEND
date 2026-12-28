# Learnify — Phase 1 Critical Backend Security Fixes Report

**Date:** 2026-12-28  
**Scope:** Phase 1 Critical Backend Security Fixes **ONLY** (non-breaking PHP containment + Apache 2.4 `.htaccess` protection)  
**Zero Touch Confirmation:** Android Java/XML, React (`learnify-web/`), Django (`learnify_backend/`), production MySQL (`learnify_db`), existing Excel workbooks, original test results, and Git commits/branches/history were **NOT** modified.

---

## 1. Backup Locations (SHA-256 Verified, Zero Overwrites)

Backup directory: `C:\xampp\htdocs\Learnify\testing\backups\phase1_20261228\`  
Manifest: [backup_manifest.json](file:///C:/xampp/htdocs/Learnify/testing/backups/phase1_20261228/backup_manifest.json)

| File | Original Size (B) | SHA-256 | Backup Status |
| --- | :---: | --- | --- |
| `update_admin_password.php` | 790 | `5FB05308...512FA35` | Exact copy backed up |
| `list_users.php` | 1,049 | `24438CDB...319F107` | Exact copy backed up |
| `db_check.php` | 530 | `C0D1F174...385D9A7A` | Exact copy backed up |
| `test_add_user.php` | 2,295 | `FAB5727A...11A3E8A` | Exact copy backed up |
| `delete_study_material.php` | 1,339 | `75FB5791...FBFC0778` | Exact copy backed up |
| `.htaccess` | — | Did not exist pre-Phase 1 | New file |
| `uploads\.htaccess` | — | Did not exist pre-Phase 1 | New file |

---

## 2. Completed Safe Fixes (`7` Files Modified/Created)

| Defect ID | File | Vulnerability Explained | Fix Applied | Safe Test Result |
| --- | --- | --- | --- | :---: |
| **`DEF-004`** | `update_admin_password.php` | Unauthenticated HTTP endpoint reset `admin@learnify.com` to a hardcoded default password and echoed the plaintext password + bcrypt hash + raw `$stmt->error`. | Added `php_sapi_name() !== 'cli'` guard (`HTTP 403` JSON over HTTP). Removed hardcoded password; now requires `LEARNIFY_ADMIN_NEW_PASSWORD` (`>= 8` chars) env var. Removed password/hash from output; logs DB errors via `error_log()`. | **PASS** (`php -l`, CLI-guard, no-env exits `1`) |
| **`DEF-005`** | `list_users.php` | Unauthenticated HTTP endpoint dumped `SELECT * FROM users` (including password hashes) as HTML and embedded hardcoded DB credentials *(values redacted)*. | Added `php_sapi_name() !== 'cli'` guard (`HTTP 403` JSON over HTTP). Replaced hardcoded credentials with `include __DIR__ . "/config.php"`. Excluded `password` column from query. | **PASS** (`php -l`, CLI-guard, no creds, no `SELECT *`) |
| **`UNLOG-01`** | `db_check.php` | Unauthenticated DB health check exposed hardcoded DB credentials *(values redacted)*, DB name, and raw `$conn->connect_error`. | Added `php_sapi_name() !== 'cli'` guard (`HTTP 403` JSON over HTTP). Replaced hardcoded credentials with `include __DIR__ . "/config.php"` and removed raw error/DB name output. | **PASS** (`php -l`, CLI-guard, no creds, no raw error) |
| **`UNLOG-01`** | `test_add_user.php` | Unauthenticated test fixture script inserted a synthetic Student using a **plaintext** password on every HTTP request and echoed raw `$stmt->error`. | Added `php_sapi_name() !== 'cli'` guard (`HTTP 403` JSON over HTTP). Uses `password_hash(..., PASSWORD_BCRYPT)` with env/random password and logs errors via `error_log()`. | **PASS** (`php -l`, CLI-guard, bcrypt, no raw error) |
| **`DEF-037`** | `delete_study_material.php` | Accepted GET/POST with no method check and called `@unlink($file_path)` directly without canonical path confinement (arbitrary file deletion risk). Verified both Android (`ApiService.java:155-157`) and React (`studyMaterialsService.ts:83`) send `POST`. | Enforced `$_SERVER['REQUEST_METHOD'] === 'POST'` (`HTTP 405` otherwise). Added `realpath()` canonical confinement ensuring deleted file strictly resides inside `uploads/study_materials/` (`DIRECTORY_SEPARATOR` prefix check + `is_file()`). Preserved exact JSON response contract. | **PASS** (`php -l`, `../../config.php` & `../../.htaccess` blocked, real `.pdf` allowed) |
| **`DEF-038` (subset)** | `.htaccess` *(new)* | Root `.htaccess` did not exist — exposed `.git/`, `debug_archive/` (`14` PHP files), `php_errors.log`, `payload.json`, `Learnify.code-workspace`, directory listings, and diagnostic scripts. | Created Apache 2.4 `.htaccess` with `Options -Indexes`, `ServerSignature Off`, `RewriteRule` deny for `.git/` & `debug_archive/`, and `<FilesMatch>` deny for `.env*`, `.sql`, `.bak`, `.log`, `payload.json`, `Learnify.code-workspace`, `composer.*`, and CLI-only admin/debug PHP scripts. Preserves all API endpoints, `learnify-web/`, and PDF downloads. | **PASS** (static directives); HTTP runtime **BLOCKED** (Apache not running) |
| **`DEF-038` (subset)** | `uploads\.htaccess` *(new)* | `uploads/` lacked access controls to prevent executing uploaded PHP/script files. | Created Apache 2.4 `uploads/.htaccess` with `Options -Indexes -ExecCGI`, `<FilesMatch>` deny for `.php*`, `.phtml`, `.phar`, `.pl`, `.py`, `.cgi`, `.sh`, `.exe`, `.bat`, `.cmd`, `.htaccess`, `.htpasswd`, and `Header always set X-Content-Type-Options "nosniff"`. | **PASS** (static directives); HTTP runtime **BLOCKED** (Apache not running) |

---

## 3. Safe Verification Summary

- **Evidence files:** [phase1_security_test_results.json](file:///C:/xampp/htdocs/Learnify/testing/documentation/phase1_security_test_results.json) & [phase1_static_php_audit_after.json](file:///C:/xampp/htdocs/Learnify/testing/documentation/phase1_static_php_audit_after.json)
- **Overall checks:** `8` **PASS** · `1` **PARTIAL** · `4` **BLOCKED** · `0` **FAIL**
- **Static PHP scanner delta (`static_php_audit.py`):** Total findings reduced from **`47` → `44`**. Content rule `SEC-RULE-002` (`SELECT * FROM users`) is **eliminated**. The `3` remaining Phase 1 matches (`SEC-RULE-001`, `SEC-RULE-014`, `SEC-RULE-015`) are **filename-only checks** because the scripts were safely preserved on disk (CLI-guarded + `.htaccess`-denied) rather than deleted.
- **Apache HTTP runtime verification:** **BLOCKED** because `httpd.exe` is currently stopped and live HTTP checks against active servers require your go-ahead.

---

## 4. Items Held / Stopped — Explicit Approval Required Before Changing

Do **NOT** implement without your separate explicit approval:

1. **`DEF-006` (Critical — Zero PHP auth / JWT / RBAC / CSRF across `50/50` endpoints):** Adding server-side auth middleware in PHP alone would **immediately break 100% of Android and React logins/API calls**. Requires coordinated design & update across PHP + Android + React.
2. **`DEF-007` (Critical — `reset_password.php` email-only reset):**
   - *Option A (fast containment):* Return `HTTP 403` JSON disabling direct reset (matches Web `ResetPasswordPage.tsx`), intentionally disabling Android `ForgotPasswordActivity` until Option B ships.
   - *Option B (full fix):* Requires a DB schema migration (`password_reset_tokens` table) + email/OTP delivery provider.
3. **`DEF-013` (Critical — `submit_attendance.php` empty `class_name` full-date `DELETE`):** Must coordinate with Android `StaffAttendanceActivity` (which currently sends `class_name=""`).
4. **`DEF-021` (Critical — Django `settings.py` & `quiz/views.py`):** Explicitly excluded from Phase 1 ("Do not modify Django code in this phase").
5. **Credential Rotation & Git History Audit:** Because `list_users.php` and `db_check.php` previously contained hardcoded DB credentials *(redacted)*, rotate the MySQL password and admin account password when ready, and decide whether to rewrite Git history or keep cleanup forward-only. *(Note: `config.php` was intentionally left untouched in Phase 1 — credential env-var migration is tracked in `UNLOG-02` / Phase 2.)*
6. **File Deletion Decision:** Decide whether to permanently move/delete the 4 CLI-only scripts (`update_admin_password.php`, `list_users.php`, `db_check.php`, `test_add_user.php`) and `debug_archive/` outside `C:\xampp\htdocs\Learnify\`.

---

## 5. Protection Verification

- Existing Excel master (`149,139 B`, `27-12-2026 22:55:30`) and working workbook (`174,884 B`, `28-12-2026 11:35:24`): **untouched**.
- Original static/live test result JSONs: **untouched**.
- Android, React, Django, DB schemas & production data: **untouched**.
- Git commits, branches, remotes & pushes: **none performed**.
