# Defect Fix Verification Report

**Date:** 2026-12-28
**Backup Verification:** All backups SHA-256 verified in `testing/backups/` (`def001_android_20261228/`, `mob072_admin_profile_20261228/`, `phase1_20261228/`, `batchA_fixes_20261228/`, `batchB_fixes_20261228/`).

## A. Fixed & Verified Defects
| Defect / ID | Component | Fix Summary | Verification Evidence |
|---|---|---|---|
| **DEF-001** (`MOB-071`, `SEC-260`) | Android | Declared `.AdminProfileActivity` (`exported="false"`) | Live `vivo V2141` 9/9 PASS; zero crash |
| **MOB-072** | Android | Implemented Admin Profile UI + Option B logout | Live `vivo V2141` verified (`step4`/`step7`/`step8`) |
| **Phase 1 Containment** (`DEF-004`, `DEF-005`, `UNLOG-01`, `DEF-037`, `.htaccess`) | PHP / Apache | CLI-only guards, `POST` + `realpath()` delete confinement, root & uploads `.htaccess` | `HTTP 403`/`405` confirmed live |
| **DEF-003** (`MOB-225`, `SEC-225`) | PHP | Fixed `get_my_subjects.php:94` parse error; `display_errors='0'` | `php -l` **50/50 PASS**; live GET HTTP `200`, `6` subjects |
| **DEF-019** (`WEB-026`) | React Web | `LoginRoute()` preserves validated same-role `location.state.from` | `vite build` PASS; Playwright **28/28 PASS** |
| **DEF-020** | Django | `_generate_for()` returns `(None, Response(..., 400))` for `<5` questions | Live Django `400` + SQLite `9/9` + **MySQL `learnify_test_db` `6/6` PASS** |
| **DEF-022** (`SEC-295`) | Django | `SubmitQuizAPIView` returns HTTP `409 Conflict` on duplicate `quiz_id` | SQLite `9/9` + **MySQL `learnify_test_db` `6/6` PASS** |
| **DEF-023** | Android | `isFinishing() \|\| isDestroyed()` guards + `subjectsCall.cancel()` in `AiQuizActivity.java` | Rebuilt APK installed via `adb install -r`; 3 rapid open/back cycles on `vivo V2141` → `0` `BadTokenException` |
| **SEC-166** | `quiz_ai.py` | Replaced full path error with generic `"Dataset not found"` | Isolated temp copy `exit=1`, zero path leak |
| **SEC-191** | Apache | Added `Content-Disposition: attachment` for `*.pdf` in `uploads/.htaccess` | Live `HEAD` PDF → HTTP `200`, `attachment`, `nosniff` |
| **SEC-201..206** | PHP | Replaced wildcard `*` with explicit origin allowlist + `Vary: Origin` + `204 OPTIONS` | **0** wildcard CORS PHP files remain; live untrusted/allowed verified |

## B. Pending Review — Proposed Batch B Diffs (NOT Applied on Disk)
Verified **`CHANGED=0 UNCHANGED=19`** against `testing/backups/batchB_fixes_20261228/SHA256_MANIFEST.json`.  
Full review: `testing/documentation/BatchB_Proposed_17_File_Diff_Review.md`.
- **Live-reproduced unpatched bugs on `learnify_test_db`:** `DEF-010` (`login.php?debug=1` returned `Email not found`/`debug:true`), `DEF-034` (`add_fee.php` accepted `-100`/`500`), `UNLOG-05` (`add_event.php` fatal `mysqli_sql_exception` on invalid date).
- **Also awaiting architectural approval:** `DEF-006` (PHP auth/JWT/RBAC/CSRF), `DEF-007` (OTP reset), `DEF-013`+`DEF-031` (attendance scoping), `DEF-021` (Django `DEBUG=False`+DRF auth), `SEC-212` (XAMPP `httpd.conf`/`php.ini`), production `CREATE INDEX` DDL (proven **8/8** `ALL`→`ref`/`index` in `learnify_test_db`).
