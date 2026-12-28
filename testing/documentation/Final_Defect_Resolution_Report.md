# Final Defect Resolution Report

**Date:** 2026-12-28
**Backup Directory (SHA-256 Verified):** `testing/backups/batchA_fixes_20261228/` (`13/13` verified in `SHA256_MANIFEST.json`) + prior `def001_android_20261228/`, `mob072_admin_profile_20261228/`, `phase1_20261228/`

## Fixed & Verified Defects

| Defect / ID | File(s) Modified | Root Cause & Minimal Fix | Verification Evidence |
|---|---|---|---|
| **DEF-001** (`MOB-071`, `SEC-260`) | `AndroidManifest.xml` | Declared `.AdminProfileActivity` (`exported="false"`) | Live `vivo V2141` 9/9 PASS; zero crash |
| **MOB-072** | `activity_admin_profile.xml`, `AdminProfileActivity.java` | Implemented Admin profile UI + Option B logout | Live `vivo V2141` verified (`step4`/`step7`/`step8`) |
| **Phase 1 Containment** (`DEF-004`, `DEF-005`, `UNLOG-01`, `DEF-037`, `.htaccess`) | 5 PHP files + root/uploads `.htaccess` | CLI-only guards, `POST` + `realpath()` delete confinement, Apache deny rules | `20` live HTTP probes (`17 P`), `403`/`405` confirmed |
| **DEF-003** (`MOB-225`, `SEC-225`) | `get_my_subjects.php` | Uncommented `if ($result && $result->num_rows > 0) {` on line 94; set `display_errors='0'` | `php -l` **50/50 PASS**; live GET HTTP `200`, `6` subjects |
| **DEF-019** (`WEB-026`) | `learnify-web/src/App.tsx` | `LoginRoute()` preserves validated same-role `location.state.from` | `npm.cmd run build` PASS (`993ms`); Playwright **28/28 PASS** |
| **DEF-020** | `learnify_backend/quiz/views.py:130` | Return `(None, Response(..., 400))` tuple for `<5` questions | `run_django_quiz_isolated.py` **9/9 PASS** |
| **DEF-022** (`SEC-295`) | `learnify_backend/quiz/views.py:186` | Return HTTP `409 Conflict` if `QuizResult` already exists / `IntegrityError` | `run_django_quiz_isolated.py` **9/9 PASS** |
| **DEF-023** | `AiQuizActivity.java` | Guarded 3 Retrofit `AlertDialog` callbacks with `isFinishing() \|\| isDestroyed()`; cancel call in `onDestroy()` | Gradle `assembleDebug` PASS (`11s`), cert matched, `adb install -r` Success *(quick-back live check pending phone unlock)* |
| **SEC-166** | `C:\learnify_ai\quiz_ai.py:61` | Replaced path-leaking error with generic `"Dataset not found"` | Verified on isolated temp copy (`exit=1`, zero path leak) + valid run (`exit=0`, 5 questions) |
| **SEC-191** | `uploads/.htaccess` | Added `Content-Disposition: attachment` for `*.pdf` | Live `HEAD` PDF → HTTP `200`, `attachment`, `nosniff` |
| **SEC-201..206** | `config.php`, `start_quiz.php`, `submit_quiz.php` + removed dupes in 4 PHP files | Replaced wildcard `*` with explicit origin allowlist + `Vary: Origin` + `204 OPTIONS` | Untrusted Origin → empty `ACAO`; `localhost:5173` → exact match; **0** wildcard PHP files remain |

## Open Defects Requiring Separate Explicit Approval
1. **Architecture / Auth:** `DEF-006` (PHP session/JWT/RBAC/CSRF across 50 endpoints), `DEF-007` (`reset_password.php` OTP/token provider), `DEF-013` (`submit_attendance.php` scoped `DELETE` paired with `DEF-031`), `DEF-021` (Django `DEBUG=False`, env vars, DRF auth).
2. **Database Schema / DDL:** `PERF-295` (`get_latest_quiz_result.php` missing `quiz_attempts` table → HTTP 500) and `PERF-288..297` (8 missing MySQL indexes causing `type=ALL` scans).
3. **System / Server Config:** `SEC-212` (global XAMPP `httpd.conf` `ServerTokens Prod` & `php.ini` `expose_php = Off`).
4. **Functional / Safety Design:** `SEC-165` (`quiz_ai.py` formula sanitizer — left unpatched intentionally to avoid altering math options like `"-5"` in JSON; `0/15,000` current CSV cells start with `=,+,-,@`), `DEF-011`/`DEF-040` (PDF `%PDF-` magic bytes + Android streaming), `DEF-015`/`DEF-033` (Android logout clearing prefs + Staff logout trigger), `DEF-002` (`ApiClient.java` leading spaces + BuildConfig URL), `DEF-039`/`UNLOG-06` (Android release keystore & R8/ProGuard).
