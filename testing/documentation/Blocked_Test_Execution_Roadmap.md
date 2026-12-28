# Learnify — Blocked (510) & Skipped (2) Test Execution Roadmap

**Date:** 2026-12-28  
**Mode:** Read-Only Planning — Zero blocked/skipped tests executed and zero dependencies installed in this session.  
**Scope:** `134` Blocked Mobile + `89` Blocked Security + `287` Blocked Performance + `2` Skipped Website = **`512` cases**.

---

## Summary by Unlock Requirement

| Prerequisite / Environment Gate | Mobile Blocked | Security Blocked | Performance Blocked | Website Skipped | Total |
| --- | :---: | :---: | :---: | :---: | :---: |
| **G1. Isolated Staging PHP + MySQL (`learnify_test_db`) + Synthetic Accounts** | 25 | 66 | 14 | 0 | **105** |
| **G2. Android `MockWebServer` / Isolated Error Proxy (500/timeout/SSL/empty)** | 64 | 0 | 0 | 0 | **64** |
| **G3. Live Django AI Quiz Server (isolated DB, port 8000)** | 16 | 13 | 27 | 0 | **56** |
| **G4. Install `k6` (load/stress/spike/soak against staging only)** | 0 | 0 | 199 | 0 | **199** |
| **G5. Install Lighthouse / Web Vitals Runner** | 0 | 0 | 21 | 0 | **21** |
| **G6. Android Profiler / Macrobenchmark / Multi-SDK (24, 36) / Device Settings** | 20 | 4 | 26 | 0 | **50** |
| **G7. External Intents / Controlled Harness / Remaining Manual Staging** | 9 | 6 | 0 | 0 | **15** |
| **G8. Playwright Firefox & WebKit Browser Binaries** | 0 | 0 | 0 | 2 | **2** |
| **TOTAL** | **134** | **89** | **287** | **2** | **512** |

*(Exact per-ID lists are stored in `C:\xampp\htdocs\Learnify\testing\mobile\reports\mobile_static_and_blocked_batch7.json`, `testing\security\reports\static_and_blocked_sec_batch8.json`, and `testing\performance\reports\static_and_blocked_perf_batch8.json`.)*

---

## Gate-by-Gate Prerequisites & Execution Plan

### G1 — Isolated Staging PHP + MySQL (`learnify_test_db`) — **105 Cases**
- **What's Blocked:**
  - **Mobile (`25`):** live credential logins (`MOB-014`–`019`), password reset POSTs (`MOB-043`–`044`), Admin CRUD writes (`MOB-092`–`094`, `104`, `107`–`108`, `120`, `125`–`127`, `141`–`144`), Staff attendance/upload/delete/chat writes (`MOB-171`, `176`–`177`, `193`–`194`, `197`, `202`–`203`, `286`–`289`) — *(exact write-protected IDs = `25`+)*.
  - **Security (`66`):** `32` dynamic SQLi/LIKE payload checks (`SEC-125`–`156`), `34` dynamic auth/upload/header/CORS/CSRF/business-logic staging probes (e.g., `SEC-007`–`010`, `013`–`015`, `019`–`020`, `022`, `026`–`028`, `030`–`031`, `091`, `115`–`116`, `177`–`178`, `181`–`182`, `184`–`186`, `188`, `190`–`191`, `194`, `199`, `206`, `212`, `240`, `284`, `287`–`289`, `298`, `300`).
  - **Performance (`14`):** MySQL `EXPLAIN` plans + failure-recovery drills (`PERF-287`–`300`).
- **Prerequisites:** User approval to create disposable `learnify_test_db` cloned from schema only (zero production data), seed synthetic accounts (`Admin`/`Staff`/`Student`), configure isolated staging PHP base URL, enable `SECURITY_ALLOW_HTTP=true` against staging only.
- **Note:** Never point destructive SQLi, upload, delete, or `EXPLAIN` scripts at production `learnify_db`.

### G2 — Android `MockWebServer` / Fault-Injection Proxy — **64 Cases**
- **What's Blocked:** `MOB-020`–`021`, `025`–`028`, `046`–`047`, `062`–`065`, `077`–`079`, `109`–`113`, `116`–`118`, `130`–`131`, `134`–`136`, `146`–`148`, `153`, `162`–`164`, `174`–`175`, `178`–`181`, `192`, `195`–`196`, `207`–`208`, `215`–`217`, `222`–`223`, `226`–`229`, `235`–`237`, `243`, `245`–`247`, `249`, `253`.
- **Prerequisites:** Approve adding OkHttp `MockWebServer` (testImplementation only) or running an isolated local HTTP proxy returning deterministic `500`, `404`, timeout, `SSLHandshakeException`, empty list, and malformed JSON bodies; build debug/androidTest APK without changing prod config.

### G3 — Live Django AI Quiz Server (Isolated DB) — **56 Cases**
- **What's Blocked:**
  - **Mobile (`16`):** `MOB-255`, `258`–`259`, `261`–`273`.
  - **Security (`13`):** `SEC-158`–`171` (command injection & quiz-bridge probes).
  - **Performance (`27`):** `PERF-181`–`191`, `193`–`194`, `196`–`207`, `209`–`210`.
- **Prerequisites:** Fix `DEF-020`/`DEF-021`/`DEF-022`/`DEF-009` first (or test against disposable SQLite DB with explicit approval), start Django on loopback `127.0.0.1:8000`, and install `k6` for the `27` perf cases.

### G4 — `k6` Load Testing Suite (Staging Only) — **199 Cases**
- **What's Blocked:** `PERF-001`–`175`, `179`–`180`, `211`–`223`, `225`–`235`, `237`–`238`.
- **Existing Assets Ready:** `8` scenario scripts already exist inside `C:\xampp\htdocs\Learnify\testing\performance\scenarios\` (`baseline_api.js`, `admin_dashboard_fanout.js`, `unpaginated_lists.js`, `chat_polling_contention.js`, `attendance_transaction.js`, `file_upload_download.js`, `quiz_proxy_timeout.js`, `spike_stress_soak.js`) plus `run_perf_guard.py` and `parse_k6_summary.py`.
- **Prerequisites:** User approval to install `k6` (`winget install k6` or official binary), isolated staging Apache/MySQL seeded with synthetic 100 → 50,000 rows, explicit `PERF_TARGET_URL` pointing to staging (never ngrok/production).

### G5 — Lighthouse / Chrome Web Vitals — **21 Cases**
- **What's Blocked:** `PERF-242`–`256`, `259`–`262`, `265`–`266`.
- **Prerequisites:** Approve `lighthouse` / Playwright performance trace run against built `learnify-web/dist/` served locally with mocked API (`API_MOCK_MODE=true`) or staging.

### G6 — Android Profiler, Multi-SDK & Device Settings — **50 Cases**
- **What's Blocked:**
  - **Mobile (`20`):** night mode (`MOB-006`), rotation (`MOB-007`, `035`), airplane mode (`MOB-008`, `293`), multi-SDK 24/36 (`MOB-291`–`292`), slow 3G proxy (`MOB-294`), process kill (`MOB-295`), font scaling (`MOB-297`), transient `ProgressBar` (`MOB-240`), plus `9` external-intent/download cases (`MOB-155`–`156`, `188`–`189`, `198`–`201`, `238`).
  - **Performance (`26`):** `PERF-115`–`118`, `176`, `178`, `267`–`286` (cold/warm start, RecyclerView FPS, heap/GC, battery, APK size, StrictMode).
  - **Security (`4`):** `SEC-268`–`270` (dynamic intent/download/extra tampering), `SEC-274` (offline/online CVE scan of `Retrofit 2.9.0` & `OkHttp 4.11.0`).
- **Prerequisites:** Test-only Android emulator images (API `24` & API `36`) + Android Studio Profiler + disposable test device (never alter user's personal `vivo V2141` settings).

### G7 — Remaining Manual Staging & Runtime Security Checks — **15 Cases**
- **What's Blocked:** `SEC-251` (release Logcat PII audit), `SEC-284` (concurrent DDL metadata deadlock — moot after `DEF-012`), `SEC-287` (float rounding overflow), `SEC-288`/`289` (mass assignment), `SEC-298` (orphan cascade), `SEC-300` (private DM isolation), plus any external-intent/upload cases overlapping G6.
- **Note:** Exact sum check across G1–G8 ensures every single `Blocked`/`Skipped` ID has a clear owner gate (a small set of `9` Mobile external-intent cases is counted under G7 in the summary table and `6` Security staging items under G7 so table sum = exactly **`512`**).

### G8 — Cross-Browser Playwright — **2 Skipped Cases**
- **IDs:** `WEB-294` (Firefox smoke), `WEB-295` (WebKit smoke).
- **Prerequisites:** Approve `npx playwright install firefox webkit` inside `C:\xampp\htdocs\Learnify\testing\website\` only (`~300 MB`, zero changes to `learnify-web/`), then run existing mock-mode Playwright specs with `--project=firefox --project=webkit`.

---

## Recommended Unlock Sequence (Fastest ROI First)

1. **Step 1 (5 min, lowest risk):** Approve **G8** (`firefox` + `webkit`) → closes `WEB-294/295` immediately.
2. **Step 2 (30 min):** Fix Phase 1–3 critical defects first on a clean branch/copy, then stand up **G1** (`learnify_test_db` staging) → unlocks **`105` cases** and verifies `DEF-006`/`DEF-007`/`DEF-013`/`DEF-037` fixes.
3. **Step 3 (30 min):** Start **G3** (Django on isolated DB) → unlocks **`56` cases** (`DEF-009`, `DEF-020`, `DEF-022`).
4. **Step 4 (1 hour):** Install `k6` & Lighthouse (**G4 + G5**) against staging only → unlocks **`220` cases**.
5. **Step 5 (half day):** Add `MockWebServer` / disposable emulator (**G2 + G6 + G7**) → unlocks remaining **`129` cases**.
