# Security Testing Report (Final Verified)

**Date:** 2026-12-28
**Final Status (`SEC-001`–`300`):** **`83 Passed · 147 Failed · 70 Blocked · 0 Not Executed`** *(+9 SQLi Passed vs. `1200_FINAL.xlsx`)*

## Live-Verified Protections
- **SQL Injection (`SEC-125, 129, 130, 131, 132, 133, 134, 135, 136`):** **`9/9 PASS`** against real PHP 8.2 + MySQL 8.0.44 `learnify_test_db` (`sql_err=False`, prepared statements blocked bypass).
- **Webroot & Upload Containment:** `HTTP 403` on sensitive/CLI paths & directory listings; `HTTP 405` on `GET /delete_study_material.php`; PDF `X-Content-Type-Options: nosniff` + `Content-Disposition: attachment`.
- **CORS Hardening:** `0` wildcard `Access-Control-Allow-Origin: *` across all `50` root PHP files; untrusted origin gets empty `ACAO`, allowed `http://localhost:5173` gets exact match + `Vary: Origin`.
- **AI Quiz & `quiz_ai.py`:** `SEC-163/164` injection blocked, `SEC-166` path leak fixed, `SEC-295` duplicate submit returns `409 Conflict`, `SEC-260` `DEF-001` fixed live.

## Confirmed Open Risks
- **Live-reproduced on `learnify_test_db` (pending Batch B approval):** `DEF-010` (`login.php?debug=1`), `DEF-034` (`add_fee.php`), `UNLOG-05` (`add_event.php` uncaught `mysqli_sql_exception`).
- **Architectural / Approval-gated:** `DEF-006` (zero server-side PHP auth/JWT/RBAC/CSRF), `DEF-007` (`reset_password.php`), `DEF-021` (Django `DEBUG=True` & DRF auth), `SEC-212` (global XAMPP `Server`/`X-Powered-By`), `SEC-165` (missing CSV formula sanitizer; `0/15,000` current CSV cells trigger).
- **70 Blocked:** Dynamic auth/BOLA/CSRF/upload exploit suites requiring staging auth harness / explicit approval.
