# Student AI Quiz Testing Report (Final Verified)

**Date:** 2026-12-28
**Test Cases:** `MOB-255`–`MOB-276` (`22` cases: `8` Passed, `0` Failed, `14` Blocked)

## Verified Across 3 Distinct Layers (Never Mixed)
1. **Live Device (`vivo V2141`, Read-Only):** All 10 subjects, `Easy`/`Medium`/`Hard` levels, `physics`+`Hard` selection, `"Please select a subject"` Toast (`MOB-261`), `imgBack` return, OkHttp `188–258ms`, and **`DEF-023` quick-back 3× rapid test (`0` `BadTokenException`)**.
2. **Live Already-Running Django (`127.0.0.1:8000`, PID `21804`, Read-Only):** `8/8 PASS` (`GET /api/quiz/subjects/` `200`, `1,501` questions, `min_count` checks, `404` unknown route, **`DEF-020` `400`** on invalid subject, zero DB writes).
3. **Isolated MySQL `learnify_test_db` Backend Integration (`6/6 PASS`):** `POST /api/quiz/start/` creates **5 unique MCQs**; `POST /api/quiz/submit/` scores **3/5 (60%)**, **5/5 (100%)**, **0/5 (0%)**; **`DEF-020` `<5` questions → HTTP `400`**; **`DEF-022` duplicate submit → HTTP `409 Conflict`**. `PROD_UNCHANGED=True` (`quiz_question=1501, quiz_quiz=18, quiz_quizquestion=90, quiz_quizresult=11`).
4. **Remaining Blocked (`14`):** `MOB-262, 263, 266..273` (live-device quiz player/submit gated on staging phone URL), `MOB-258, 259, 264, 265` (require `MockWebServer` fault injection).
