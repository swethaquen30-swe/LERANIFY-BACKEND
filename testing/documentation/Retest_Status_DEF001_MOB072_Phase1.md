# Learnify — Retest Checkpoint (`DEF-001`, `MOB-072`, Phase 1)

**Date:** 2026-12-28T13:18+05:30  
**Device:** `vivo V2141` (`1388583007000TA`, Android 14 / SDK 34, PID `12704` unchanged throughout)  
**Active Services:** Apache `httpd` (`18804`, `26972`), MySQL `mysqld` (`5320`, `6124`), `ngrok` (`21080`, `21160`) · **Django port `8000`: STOPPED**.  
**Baseline Workbooks:** Untouched (`Complete_Software_Testing_Suite.xlsx` + `Complete_Software_Testing_Suite_LIVE_ANDROID_WORKING.xlsx`).

---

## 1. Admin Profile (`DEF-001` / `MOB-072` / `SEC-260`) — Complete 9-Step Live Retest

| Step | Verification Check | Status | Actual Evidence |
| :---: | --- | :---: | --- |
| 1 | `AdminDashboardActivity` visible | **PASS (Live)** | `topResumedActivity` confirmed `.AdminDashboardActivity` (`step1_admin_dashboard.png`). |
| 2 | Tap `AD` badge → `AdminProfileActivity` opens | **PASS (Live)** | Tapped `txtProfileBadge` (`972,178`); opened `.AdminProfileActivity` with no crash. |
| 3 | Actual Admin profile data loaded from API | **PASS (Live)** | Populated `SA` initials, `System Admin`, `Admin`, email (`<redacted>`, non-placeholder), Phone `—` (empty in DB), Gender hidden (empty in DB), Date of Joining `2026-01-03`; `txtProfileError` hidden; zero password/fake fields. |
| 4 | Capture screenshot evidence | **PASS (Live)** | `testing/mobile/reports/screenshots/mob072/step4_admin_profile_loaded.png` (`123,647 B`). |
| 5 | Tap Back arrow (`imgBack`) → `AdminDashboardActivity` | **PASS (Live)** | Tapped `imgBack` (`100,168`); `topResumedActivity` returned cleanly to `.AdminDashboardActivity`. |
| 6 | Re-open `AdminProfileActivity` | **PASS (Live)** | Tapped `txtProfileBadge` again; opened `.AdminProfileActivity` cleanly. |
| 7 | Tap `Log Out` → confirmation dialog appears | **PASS (Live)** | Dialog shown: title `"Log Out"`, message `"Are you sure you want to log out?"`, buttons `"Cancel"` / `"Log Out"` (`step7_logout_confirm_dialog.png`). |
| 8 | Tap `Cancel` only → session & `learnify_prefs` preserved | **PASS (Live)** | Remained on `.AdminProfileActivity` (`step8_after_cancel_still_profile.png`); read-only `learnify_prefs.xml` confirmed `role=Admin`, `user_id=4` preserved. |
| 9 | Inspect Logcat for crashes/exceptions | **PASS (Live)** | PID `12704` unchanged (`same=True`); **0** `FATAL EXCEPTION`, **0** `ActivityNotFoundException`, **0** `BadTokenException`, **0** Java/app errors. *(Note: 1 benign Android 14 `E BLASTBufferQueue: Applying pending transactions on dtor 1` surface log on activity close.)* |

**Final Retest Verdict:**
- **`DEF-001` (`MOB-071`):** **RESOLVED & VERIFIED LIVE** (manifest crash fixed, zero `ActivityNotFoundException`).
- **`MOB-072`:** **RESOLVED & VERIFIED LIVE** (clean Admin-themed UI with verified API fields, Back nav, Logout confirmation/Cancel, no bottom nav).
- **`SEC-260`:** **RESOLVED** (static manifest declaration verified + live launch verified).
- **Prior `Option B` Logout Session Clear (earlier user action):** Confirmed `learnify_prefs.xml` cleared to `<map />` when Logout was confirmed earlier; not re-triggered during this read-only verification.

---

## 2. Exact Remaining Test Case Baseline (`Complete_Software_Testing_Suite_LIVE_ANDROID_WORKING.xlsx`)

| Suite | Total | Passed | Failed | Blocked | Skipped | Not Executed |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Mobile (`MOB-001`–`300`) | 300 | 140 | 26 | 134 | 0 | **0** |
| Website (`WEB-001`–`300`) | 300 | 297 | 1 | 0 | 2 | **0** |
| Security (`SEC-001`–`300`) | 300 | 44 | 167 | 89 | 0 | **0** |
| Performance (`PERF-001`–`300`) | 300 | 6 | 7 | 287 | 0 | **0** |
| **TOTAL** | **1,200** | **487** | **201** | **510** | **2** | **0** |

> *Note:* Zero `Not Executed` test cases remain across the entire 1,200-case suite. The `510` **Blocked** and `2` **Skipped** cases (`WEB-294`, `WEB-295`) are tracked with exact prerequisites in [Blocked_Test_Execution_Roadmap.md](file:///C:/xampp/htdocs/Learnify/testing/documentation/Blocked_Test_Execution_Roadmap.md).

## 3. Ready-to-Retest Fixed IDs (Pending Formal Retest Sync Into Separate Workbook Copy)
- **Phase 1 Backend Fixes (already verified via `php -l` + live Apache HTTP `25/25` probes):** `SEC-081`, `SEC-082`, `SEC-084`, `SEC-085`, `SEC-087`–`090`, `SEC-099`, `SEC-101`, `SEC-102`, `SEC-189`, `SEC-196`–`198`, `SEC-241` *(note: `POST delete_study_material.php` requires isolated staging DB to retest safely)*.
- **Android Fix (code/build verified; live UI sign-off pending Admin login):** `MOB-071`, `MOB-072`, `SEC-260`.
