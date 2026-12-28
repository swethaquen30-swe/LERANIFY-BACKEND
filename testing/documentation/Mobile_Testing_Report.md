# Mobile Testing Report (Final Verified)

**Date:** 2026-12-28
**Device:** `vivo V2141` (`1388583007000TA`, Android 14 / SDK 34)
**Final Status (`MOB-001`–`300`):** **`145 Passed · 23 Failed · 132 Blocked · 0 Not Executed`**

- **Live-verified fixes:** `DEF-001` (`MOB-071`), `MOB-072` (Admin Profile UI + Option B logout), `DEF-023` (`AiQuizActivity` `BadTokenException` — 3 rapid open/back cycles, `0` crashes), `MOB-225` (`DEF-003` backend HTTP `200`, `6` subjects).
- **Live Student AI Quiz read-only:** All 10 subjects, Easy/Medium/Hard dropdowns, `physics`+`Hard` selection, `"Please select a subject"` Toast, back nav, and OkHttp `188–258ms` verified (`Student_AI_Quiz_Live_Verification_Report.md`).
- **Pending Batch B Android fixes (not yet applied):** `ApiClient.java` (`DEF-002`), Dashboard logouts (`DEF-015`), `StaffProfileActivity.java` (`DEF-033`), `AiQuizActivity.java` (`MOB-276`).
- **132 Blocked:** Live-device write/submit flows (backend AI Quiz verified separately `6/6` on MySQL `learnify_test_db`), `MockWebServer` fault injection, API 24/36 emulators (`android-36` image downloaded, `0` AVDs created; `android-24` absent).
