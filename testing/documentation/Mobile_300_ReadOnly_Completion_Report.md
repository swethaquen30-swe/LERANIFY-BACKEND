# Learnify — Mobile 300-Case Strict Read-Only Retest Status

**Date:** 2026-12-28T13:40+05:30  
**Mode:** Strict Read-Only (zero DB writes, zero source-code edits, Django loopback-only and stopped immediately after tests)

---

## 1. Completed & Verified Items (`4 / 4` Batch 9 Live Verifications — **PASS**)

1. **Workbook Backup (SHA-256 Verified):**
   - `C:\xampp\htdocs\Learnify\testing\backups\mob_retest_wb_20261228\Complete_Software_Testing_Suite_LIVE_ANDROID_WORKING.xlsx` (`174,884 B`, SHA-256: `389F9BF8D8DCDD827BD080ACDEC3850FD49D883EBAC993693A35E14EC6DF8F05`).
2. **Separate Retest Workbook Updated (`MOB-071`, `MOB-072`, `MOB-255`, `MOB-261` → `Passed`):**
   - `C:\xampp\htdocs\Learnify\testing\test-cases\Complete_Software_Testing_Suite_MOBILE_RETEST_WORKING.xlsx` (`175,179 B`, `ZIP bad=None`, `0 inlineStr`).
   - Original master (`149,139 B`, `27-12-2026 22:55:30`) and baseline working workbook (`174,884 B`, `28-12-2026 11:35:24`): **untouched**.
3. **Django Loopback (`127.0.0.1:8000`) & PHP Proxy GET Checks — PASS (Zero DB Writes):**
   - `GET http://127.0.0.1:8000/api/quiz/subjects/` → **HTTP `200`** (`10` subjects; `ai_ready: false`).
   - `GET http://127.0.0.1/Learnify/get_quiz_subjects.php` → **HTTP `200`** (same `10` subjects).
   - **Django stopped immediately after testing** (`PORT_8000_OPEN=False`, zero leftover Python processes).
   - **Database row counts strictly unchanged (Before == After):**
     - `quiz_question`: **`1,501`** → **`1,501`**
     - `quiz_quiz`: **`18`** → **`18`**
     - `quiz_quizresult`: **`11`** → **`11`**
4. **Live `MOB-255` & `MOB-261` on `vivo V2141` (Android 14 / SDK 34, Student `user_id=11`) — PASS:**
   - **`MOB-255` (PASS — Live):** `AiQuizActivity` called `GET https://.../Learnify/get_quiz_subjects.php` (`HTTP 200`, `525 ms`), enabled `btnStartQuiz`, and populated `spinnerSubjectAi` with **`Select Subject`** plus all **`10`** subjects (`maths`, `accountancy`, `biology`, `chemistry`, `computer science`, `english`, `history`, `physics`, `science`, `zoology`).
     - Evidence: `testing/mobile/reports/screenshots/mob_quiz_ro/02_mob255_ai_quiz_loaded.png` (`170,383 B`), `03_mob255_spinner_dropdown.png` (`193,303 B`), `03_mob255_spinner_dropdown.xml` (`5,025 B`).
   - **`MOB-261` (PASS — Live):** Tapping `Start Quiz` with **`Select Subject`** selected displayed Toast **`"Please select a subject"`** and kept `topResumedActivity` on `.AiQuizActivity` (`QuizPlayerActivity` **NOT** launched; zero quiz started; zero DB writes).
     - Evidence: `testing/mobile/reports/screenshots/mob_quiz_ro/04_mob261_select_subject_toast.png` (`181,163 B`), `04_before_mob261.xml` (`20,331 B`).
   - **Logcat:** `testing/mobile/reports/screenshots/mob_quiz_ro/mob255_261_logcat.txt` — confirmed `Displayed .AiQuizActivity (+195ms)`, OkHttp `200` (`525ms`), **0** `FATAL EXCEPTION`, **0** `BadTokenException`, **0** `QuizPlayerActivity` launches.

---

## 2. Updated Mobile & Combined 1,200-Case Totals (`MOBILE_RETEST_WORKING.xlsx`)

| Suite | Total | Passed | Failed | Blocked | Skipped | Not Executed |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Mobile (`MOB-001`–`300`)** | 300 | **144** | **24** | **132** | 0 | 0 |
| Website (`WEB-001`–`300`) | 300 | 297 | 1 | 0 | 2 | 0 |
| Security (`SEC-001`–`300`) | 300 | 44 | 167 | 89 | 0 | 0 |
| Performance (`PERF-001`–`300`) | 300 | 6 | 7 | 287 | 0 | 0 |
| **TOTAL** | **1,200** | **491** | **199** | **508** | **2** | **0** |

> *Honest distinction:* **`144` Mobile Passed** = **`114` live-device verified** (`+MOB-071`, `+MOB-072`, `+MOB-255`, `+MOB-261`) + **`30` read-only static source verified**. **`48.0%`** pass rate on Mobile (`40.92%` across all 1,200 cases).

---

## 3. Remaining `132` Blocked Mobile Test Cases (Why Still Blocked)

- **`64` — Requires `MockWebServer` / fault-injection proxy** (HTTP 500, timeout, SSL, empty list, malformed JSON): `MOB-020`–`021`, `025`–`028`, `046`–`047`, `062`–`065`, `077`–`079`, `109`–`113`, `116`–`118`, `130`–`131`, `134`–`136`, `146`–`148`, `153`, `162`–`164`, `174`–`175`, `178`–`181`, `192`, `195`–`196`, `207`–`208`, `215`–`217`, `222`–`223`, `226`–`229`, `235`–`237`, `243`, `245`–`247`, `249`, `253`.
- **`14` — Remaining AI Quiz cases** (`MOB-258`, `259`, `264`, `265`, `267` need mock empty/error/single-subject responses; `MOB-262`, `263`, `266`, `268`–`273` require starting & submitting a quiz attempt writing to `learnify_db`).
- **`34` — Live credential logins / DB write-protected flows:** `6` credential logins (`MOB-014`–`019`), `2` password resets (`MOB-043`–`044`), and `26` CRUD/attendance/upload/delete/chat writes (`MOB-092`–`094`, `104`, `107`–`108`, `120`, `125`–`127`, `141`–`144`, `171`, `176`–`177`, `193`–`194`, `197`, `202`–`203`, `286`–`289`).
- **`20` — Device settings / multi-SDK / external intents:** `MOB-006` (night mode), `007`/`035` (rotation), `008`/`293` (airplane mode), `240` (transient ProgressBar), `291`–`292` (API 24/36), `294` (slow 3G proxy), `295` (process kill), `297` (font scaling), and `9` external-intent/download/file-picker cases (`MOB-155`–`156`, `188`–`189`, `198`–`201`, `238`).
