# Separate Review — Proposed Logout & Session Changes (`#13`, `#14`, `#15`)

**Status:** **NOT APPLIED** (files untouched on disk pending your explicit approval).

## 1. Current `learnify_prefs` Usage Across Roles
- Written on login in `LoginActivity.java` (`user_id`, `role`, etc.).
- Read by `AdminProfileActivity`, `StudentDashboardActivity`, `StaffDashboardActivity`, `StaffProfileActivity`, `QuizPlayerActivity`, etc.
- Currently cleared on logout **only** in `AdminProfileActivity.java` (implemented under `MOB-072` Option B).
- **Bug in `#13`, `#14`, `#15`:** Tapping Logout launches `LoginActivity` **without** clearing `learnify_prefs` and **without** `FLAG_ACTIVITY_CLEAR_TASK`. Pressing Back or inspecting preferences retains the previous `user_id`!

## 2. File-by-File Review

| # | File | Proposed Change | Session / Auth / Compatibility Impact | Risk |
|---:|---|---|---|---|
| **#13** | `AdminDashboardActivity.java:43-47` | Call `getSharedPreferences("learnify_prefs", MODE_PRIVATE).edit().clear().apply();` and add `FLAG_ACTIVITY_CLEAR_TASK` before starting `LoginActivity`. | Matches `AdminProfileActivity` Option B logout identically. Zero impact on other preferences (`learnify_prefs` stores only session keys). | Very Low |
| **#14** | `StudentDashboardActivity.java:26-34, 86-91` | (a) Replace hardcoded `String userRole = "student";` with `rolePrefs.getString("role", "")`; reject only if non-empty and not `"student"` (backward compatible if older installs didn't write `role`). (b) Clear `learnify_prefs` + add `FLAG_ACTIVITY_CLEAR_TASK` on logout. | Prevents stale cross-account session after logout and removes dead dummy role check without locking out existing signed-in Student sessions. | Low |
| **#15** | `StaffDashboardActivity.java:20-25` | Clear `learnify_prefs` + add `FLAG_ACTIVITY_CLEAR_TASK` on logout. | Prevents stale Staff session after logout. *(Note: consider also wiring a Logout confirmation dialog matching `AdminProfileActivity` if desired.)* | Very Low |

## 3. Recommended Verification After Approval
1. Sign in → confirm `learnify_prefs.xml` holds session keys.
2. Tap Logout → confirm return to `LoginActivity` and `learnify_prefs.xml` reads `<map />`.
3. Press hardware/gesture Back → confirm app exits instead of reopening the Dashboard.
4. Optionally add a shared `SessionManager.logout(Context)` helper later as a single source of truth (part of `DEF-006`).
