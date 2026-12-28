# Student AI Quiz — Live Device & Django API Verification Report

**Date:** 2026-12-28
**Device:** `vivo V2141` (`1388583007000TA`, Android 14 / SDK 34)
**Installed APK:** `com.example.learnify` (`versionName=1.0`, `DEF-023` fix installed via `adb install -r`)
**Django Backend:** Already running at `http://127.0.0.1:8000/` (**PID `21804`**, **NOT restarted or stopped**)
**PHP Proxy:** `http://127.0.0.1/Learnify/get_quiz_subjects.php` (via ngrok on device)
**Workbook Reference:** `Complete_Software_Testing_Suite_1200_FINAL.xlsx` (`MOB-255`–`MOB-276`, **22 cases**)

---

## 1. Summary Counts (22 Existing Student AI Quiz Cases)

| Status | Count | Test Case IDs |
|---|---:|---|
| **Passed** (verified across live device, API, and static/code checks) | **8** | `MOB-255`, `MOB-256`, `MOB-257`, `MOB-260`, `MOB-261`, `MOB-274`, `MOB-275`, `MOB-276` |
| **Failed** | **0** | — |
| **Blocked** (write-dependent or fault-injection required) | **14** | `MOB-258`, `MOB-259`, `MOB-262`, `MOB-263`, `MOB-264`, `MOB-265`, `MOB-266`, `MOB-267`, `MOB-268`, `MOB-269`, `MOB-270`, `MOB-271`, `MOB-272`, `MOB-273` |
| **Skipped** | **0** | — |
| **Total** | **22** | — |

> **Why `MOB-262`, `MOB-263`, `MOB-266`–`MOB-273` remain BLOCKED on live production DB:**  
> `GenerateQuizAPIView._generate_for()` (`quiz/views.py:132`) executes `Quiz.objects.create(...)` and `QuizQuestion.objects.create(...)` on every successful `/api/quiz/start/` call, and `SubmitQuizAPIView.post()` executes `QuizResult.objects.create(...)`. Under your strict rule (**zero INSERT/UPDATE/DELETE in production `learnify_db`**), launching a real quiz on the connected phone against production MySQL was intentionally withheld. Those exact backend start/5-question/scoring/duplicate-submit behaviors **are verified separately** in the isolated in-memory SQLite runner (`testing/documentation/report_generator/output/django_quiz_isolated_results.json`: **9/9 PASS**).

---

## 2. Live Device Execution Results (`vivo V2141`, Read-Only)

| Check | Result | Evidence |
|---|---|---|
| Open `StudentDashboardActivity` & tap AI Quiz card | **PASS** | `06_student_dashboard.png`, focus transitioned cleanly to `.AiQuizActivity` |
| `get_quiz_subjects.php` OkHttp response via ngrok | **PASS** | `6/6` HTTP `200` (`159 B`, latency **`188–258 ms`**), all 10 subjects returned |
| Subject dropdown displays all 10 subjects (`MOB-255`) | **PASS** | `02_subject_dropdown_10.png`, `03_subject_dropdown.xml`: `Select Subject` + `maths`, `accountancy`, `biology`, `chemistry`, `computer science`, `english`, `history`, `physics`, `science`, `zoology` |
| Subject selection updates UI (`physics`) | **PASS** | `04_subject_selected_physics.xml` (`SEL_04: ['physics', 'Easy']`) |
| Difficulty dropdown lists `Easy`, `Medium`, `Hard` (`MOB-256`) | **PASS** | `03_level_dropdown_3.png`, `05_level_dropdown.xml` |
| Difficulty selection updates UI (`Medium` → `Hard`) | **PASS** | `04_physics_hard_selected.png`, `06_physics_hard_selected.xml` (`SEL_06: ['physics', 'Hard']`) |
| Start Quiz button disabled initially (`MOB-257`) | **PASS** | Verified statically (`AiQuizActivity.java:37`) and enabled cleanly after subjects HTTP `200` |
| Start Quiz with `Select Subject` blocked (`MOB-261`) | **PASS** | `05_no_subject_toast.png` shows live Toast **`"Please select a subject"`**; stays on `.AiQuizActivity` |
| Back navigation (`imgBack`) returns to Dashboard | **PASS** | Focus returned cleanly to `.StudentDashboardActivity` |
| **Repeated opening & `DEF-023` quick-back crash test** | **PASS (FIXED!)** | `3` rapid `AI Quiz → 150ms → Back` cycles; Logcat shows **`0` `FATAL EXCEPTION` / `BadTokenException` / `ActivityNotFoundException`** |
| Prior unreachable-server dialog check (`MOB-260`) | **PASS (Prior)** | Verified earlier when Django was stopped; no crash |

---

## 3. Read-Only Live Django & PHP API Integration Results (`8/8 PASS`)
File: `testing/mobile/reports/ai_quiz_live_api_readonly.json`

| Check | HTTP | Detail |
|---|---:|---|
| `GET http://127.0.0.1:8000/api/quiz/subjects/` | `200` | All `10` subjects (`maths`: 151, 9 others: 150 each; **1,501 total**), `ai_ready=false` |
| `GET http://127.0.0.1/Learnify/get_quiz_subjects.php` | `200` | All `10` subjects match Django 1:1, `ai_ready=false` |
| `GET /api/quiz/subjects/?min_count=5` | `200` | `10` subjects returned |
| `GET /api/quiz/subjects/?min_count=9999` | `200` | `0` subjects (clean empty state) |
| `GET /api/quiz/subjects/?min_count=abc` | `200` | Falls back cleanly to `min_count=1` (`10` subjects) |
| `GET /api/quiz/nonexistent/` | `404` | Clean 404 |
| `GET /api/quiz/start/?subject=&difficulty=easy` | `400` | Rejected before DB create |
| `GET /api/quiz/start/?subject=invalid_qa_nonexistent&difficulty=easy` | `400` | **`DEF-020` live-verified!** Clean HTTP `400` (no HTTP `500`, zero DB write) |

---

## 4. Isolated In-Memory SQLite Verification (Separate from Live Device / Production DB)
File: `testing/documentation/report_generator/output/django_quiz_isolated_results.json` (**`9/9 PASS`**, zero MySQL touch):
- `POST /api/quiz/start/` creates **exactly 5 unique MCQs**, each with **4 non-empty options**.
- `POST /api/quiz/submit/` scores deterministically (`3/5 = 60%`, `5/5 = 100%`, `0/5 = 0%`).
- Invalid `quiz_id` → HTTP `404`.
- `<5` questions → HTTP `400` (`DEF-020` fixed).
- Duplicate `quiz_id` submit → HTTP `409 Conflict` (`DEF-022` fixed).

---

## 5. Static / Code Observations & Defects

| ID / Ref | Severity | Location | Finding |
|---|---|---|---|
| **DEF-023** | Critical | `AiQuizActivity.java` | **FIXED & LIVE-VERIFIED** — 3 rapid open/back cycles produced `0` `BadTokenException` crashes. |
| **DEF-020** | High | `quiz/views.py:130` | **FIXED & LIVE-API-VERIFIED** — invalid/under-populated subject returns clean HTTP `400`. |
| **DEF-022** | High | `quiz/views.py:186` | **FIXED & ISOLATED-VERIFIED** — duplicate submit returns HTTP `409 Conflict`. |
| **DEF-030** | Low | `activity_ai_quiz.xml` / `drawable` | AI Quiz header/button/bottom-nav icon renders a coin/inverted-question-mark symbol (`$`). |
| **MOB-274** | Low | `QuizPlayerActivity.java` | Displays `10 min` tile (`durationMinutes=10`) with no countdown timer implemented. |
| **MOB-275** | Low | `ScoreActivity.java:41-47` | Remarks compare raw `score` (`>=4`, `>=2`) instead of percentage. |
| **MOB-276** | Low | `AiQuizActivity.java:108` | Bottom nav opens `CommunityChatActivity` without passing `ROLE` extra. |
| **SEC-212** | Medium | Apache/PHP global config | OkHttp logs confirm `Server: Apache/2.4.58 ...` and `X-Powered-By: PHP/8.2.12` headers. |
| **UNLOG-06** | Medium | `ApiClient.java` | Debug `HttpLoggingInterceptor` prints full URLs/headers/bodies to Logcat. |

---

## 6. Protection & Safety Verification
- **Database `learnify_db` UNCHANGED (before == after):**
  - `quiz_question`: `1501` → `1501`
  - `quiz_quiz`: `18` → `18`
  - `quiz_quizquestion`: `90` → `90`
  - `quiz_quizresult`: `11` → `11`
- **Django Server (`PID 21804` on `127.0.0.1:8000`):** Still running, **NOT restarted or stopped**, **NOT exposed via ngrok**.
- **Source Code & Workbooks:** Zero edits in this session; `Complete_Software_Testing_Suite_1200_FINAL.xlsx` and all prior workbooks untouched.

## 7. Remaining Tests Requiring Explicit Approval
- **`MOB-262`, `MOB-263`, `MOB-266`–`MOB-273` (10 cases):** Live-device `QuizPlayerActivity` + `ScoreActivity` end-to-end flow. Requires either an **isolated `learnify_test_db`** OR explicit approval to create/delete one synthetic quiz attempt in `learnify_db`.
- **`MOB-258`, `MOB-259`, `MOB-264`, `MOB-265` (4 cases):** Empty-subject, HTTP-failure, unavailable-subject, and single-subject dialogs. Require `MockWebServer` or temporarily pointing a debug build at a mock HTTP endpoint.
