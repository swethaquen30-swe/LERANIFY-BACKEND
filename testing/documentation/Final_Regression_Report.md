# Final Regression Report

**Date:** 2026-12-28

| Layer | Regression Check | Result | Evidence |
|---|---|---|---|
| **PHP Backend** | `php -l` across all root PHP files | **50/50 PASS (`0` errors)** | `get_my_subjects.php` fixed (`DEF-003`) |
| **PHP Live APIs** | `ping.php`, `get_total_students.php`, `get_total_staff.php`, `get_events.php`, `get_announcements.php`, `get_my_subjects.php?class_name=10-A` | **6/6 HTTP 200** | `batchA_live_retest.json` |
| **Apache Security** | `SEC-191` PDF `Content-Disposition: attachment` + `nosniff`, `SEC-206` CORS untrusted vs allowed `OPTIONS` | **ALL_PASSED=True** | `batchA_live_retest.json` |
| **Django AI Quiz** | `run_django_quiz_isolated.py` (in-memory SQLite only) | **9/9 PASS (`0` Failed)** | `django_quiz_isolated_results.json` (`DEF-020` HTTP 400, `DEF-022` HTTP 409 closed) |
| **quiz_ai.py** | `py_compile`, valid run (`physics 10 easy`), missing-dataset temp copy (`SEC-166`) | **PASS** | Zero path leak; 5 valid questions returned |
| **React Website** | `tsc -b && vite build` | **PASS (`993ms`)** | `dist/` updated cleanly |
| **Playwright Web** | `auth-nav-extended.spec.ts` (Chromium mock mode against fresh `dist/` preview) | **28/28 PASS (`10.0s`)** | Includes **`WEB-026` PASS** (`1.6s`); Vite stopped cleanly afterward |
| **Android Build** | `gradlew assembleDebug --offline` after `DEF-023` fix | **BUILD SUCCESSFUL (`11s`)** | `10,873,897 B`, cert digest matched (`83a0b58a...480b0d`), `adb install -r` Success |
| **Android Launch** | Cold launch `.SplashActivity` on `vivo V2141` (`PID 16368`) | **0 crash lines** | Quick-back `DEF-023` & live `MOB-225` visual checks pending phone unlock |
| **Database Integrity** | Row counts across all `24` MySQL tables vs. Phase 1 baseline | **0 diffs** | `DB_INTEGRITY_CHECK: tables=24 diffs=0` |
| **Regression Count** | Previously `Passed` cases changed to `Failed` | **0 regressions** | Verified during `build_1200_final_suite.py` merge |
