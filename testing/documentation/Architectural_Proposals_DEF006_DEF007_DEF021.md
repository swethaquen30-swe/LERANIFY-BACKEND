# Architectural Proposals — `DEF-006`, `DEF-007`, and `DEF-021` (Review Only)

**Status:** **NOT IMPLEMENTED.** Zero architectural or production-config changes applied.

---

## 1. `DEF-006` — Server-Side Auth, Session/JWT, RBAC & CSRF Across 50 PHP Endpoints
- **Problem:** Endpoints currently trust client-supplied `user_id`, `role`, `sender_id`, and `created_by` with no verified server-side session token or CSRF token.
- **Recommended Design (Minimal Breakage, Phased Rollout):**
  1. Introduce `auth_middleware.php` supporting signed, expiring `HS256` JWT (Android/API `Authorization: Bearer <token>`) **and** `HttpOnly; SameSite=Lax; Secure` cookie (React Web).
  2. Issue signed token in `login.php` alongside existing `{status, role, user_id}` JSON for backward compatibility.
  3. Add server-side `users` role check (`requireRole(['Admin'])`, etc.) and ownership checks (`$authUserId === $requestedId`) endpoint-by-endpoint.
  4. Migrate Android (`OkHttp` `Interceptor` attaching Bearer token) & React (`credentials: 'include'` + `X-CSRF-Token` header) together.
- **Approval Required:** Breaking client contract across Android + React + PHP.

---

## 2. `DEF-007` — Password Reset Security (`reset_password.php` + `ForgotPasswordActivity`)
- **Problem:** `reset_password.php` overwrites any account's password given only email + new password (no OTP/token, rate limit, password policy, or session revocation). Web `ResetPasswordPage.tsx` already blocks this.
- **Recommended Design:**
  - **Immediate containment:** Disable unverified direct reset on PHP/Android until OTP delivery is configured.
  - **Full solution:** Add `password_resets` table (hashed single-use token, 15-min expiry, attempt counter), POST-only request/confirm endpoints, generic `"If registered, instructions were sent"` response, `>=8` char policy, rate limit, and revoke existing sessions (`DEF-006`).
- **Approval Required:** Email/SMS OTP provider choice + `password_resets` schema DDL.

---

## 3. `DEF-021` — Django Quiz Backend Security (`settings.py` & `quiz/views.py`)
- **Problem:** `DEBUG=True`, wildcard `ALLOWED_HOSTS`, committed `SECRET_KEY`/DB credentials, and no DRF `permission_classes` / throttling.
- **Recommended Design:**
  1. Load `SECRET_KEY`, `DEBUG` (default `False`), `ALLOWED_HOSTS` (loopback/prod host only), and DB credentials from `.env` / OS environment variables.
  2. Require a shared internal secret header (`X-Learnify-Internal-Key`) between PHP (`start_quiz.php`/`submit_quiz.php`) and Django (`quiz/views.py`) + DRF `AnonRateThrottle`/`ScopedRateThrottle`.
  3. Keep Django bound strictly to `127.0.0.1:8000` (never exposed via ngrok).
- **Approval Required:** Rotating `SECRET_KEY`/DB creds + coordinating header rollout with PHP proxy.

---

## 4. Production Index & Global Config Items (Separate Approval)
- **MySQL `CREATE INDEX` DDL:** Proven **8/8** `type=ALL` → `ref`/`index` in `learnify_test_db` (`isolated_mysql_django_and_explain.json`). Requires approval before running on production `learnify_db`.
- **`SEC-212` Server Headers:** Set `ServerTokens Prod` / `ServerSignature Off` in `C:\xampp\apache\conf\extra\httpd-default.conf` and `expose_php = Off` in `C:\xampp\php\php.ini`, then restart Apache.
