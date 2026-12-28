# Requirements-to-Test-Case Traceability Matrix

| Application Area | Source Location | Mobile IDs | Website IDs | Security IDs | Perf IDs | Automation Asset |
| --- | --- | --- | --- | --- | --- | --- |
| Splash & Routing | `SplashActivity`, `App.tsx`, `ProtectedRoute` | `MOB-001`–`008` | `WEB-001`–`014` | `SEC-031`–`032` | `PERF-267`–`269` | `SplashScreenUiTest`, `auth.spec.ts` |
| Auth & Session | `LoginActivity`, `LoginPage.tsx`, `login.php` | `MOB-009`–`036` | `WEB-015`–`034` | `SEC-001`–`036` | `PERF-005`–`008`, `214`–`215` | `LoginScreenUiTest`, `auth.spec.ts`, `baseline_api.js` |
| Password Reset | `ForgotPasswordActivity`, `ResetPasswordPage.tsx`, `reset_password.php` | `MOB-037`–`050` | `WEB-033`–`034` | `SEC-109`–`124` | — | `ForgotPasswordUiTest`, `auth.spec.ts` |
| Subscription | `SubscriptionActivity` | `MOB-051`–`056` | — | — | — | `EspressoTestPlan.md` |
| Admin Dashboard & Profile | `AdminDashboardActivity`, `AdminHomePage.tsx`, `AdminProfilePage.tsx` | `MOB-057`–`072` | `WEB-049`–`062`, `141`–`148` | `SEC-049`–`054`, `261` | `PERF-033`–`056` | `admin.spec.ts`, `admin_dashboard_fanout.js`, `android_manifest_audit.py` |
| Admin Users | `ManageUsersActivity`, `AdminUsersPage.tsx`, `*_user.php` | `MOB-073`–`096` | `WEB-063`–`090` | `SEC-037`–`040`, `082`–`085`, `127`–`132` | `PERF-057`–`062`, `248`–`250` | `admin.spec.ts`, `static_php_audit.py` |
| Admin Fees, Events, Announcements | `Fee*`, `Event*`, `Announcement*` | `MOB-097`–`150` | `WEB-091`–`140` | `SEC-043`–`048`, `133`–`137`, `285`–`292` | `PERF-063`–`080` | `admin.spec.ts`, `static_php_audit.py` |
| Staff Dashboard, Profile, Attendance | `Staff*`, `submit_attendance.php` | `MOB-151`–`186` | `WEB-149`–`180` | `SEC-055`–`060`, `277`–`280` | `PERF-127`–`154` | `staff.spec.ts`, `attendance_transaction.js` |
| Study Materials | `UploadMaterialActivity`, `StudyMaterials*`, `*_study_material.php` | `MOB-187`–`204`, `231`–`242` | `WEB-181`–`200`, `233`–`246` | `SEC-177`–`200`, `258` | `PERF-155`–`180` | `student.spec.ts`, `file_upload_download.js` |
| Notifications | `Notification*`, `StaffNotification*`, `get_*_notifications.php` | `MOB-205`–`212`, `243`–`248` | `WEB-201`–`210`, `247`–`258` | `SEC-063`–`064`, `235`–`236` | `PERF-254` | `staff.spec.ts` |
| Student Classes & Profile | `MyClassesActivity`, `StudentClassesPage.tsx`, `StudentProfile*` | `MOB-213`–`230`, `249`–`254` | `WEB-211`–`232` | `SEC-067`–`070`, `225`, `281` | `PERF-297` | `student.spec.ts`, `static_php_audit.py` |
| AI Quiz & Django Proxy | `AiQuiz*`, `QuizPlayer*`, `Score*`, `StudentQuizPlayer.tsx`, `*_quiz*.php` | `MOB-255`–`276` | `WEB-259`–`278` | `SEC-071`–`077`, `157`–`176` | `PERF-181`–`210` | `student.spec.ts`, `quiz_proxy_timeout.js` |
| Community Chat | `CommunityChat*`, `get_messages.php`, `send_message.php` | `MOB-277`–`290` | `WEB-279`–`292` | `SEC-065`–`066`, `282`–`284`, `300` | `PERF-093`–`126` | `community-chat.spec.ts`, `chat_polling_contention.js` |
| Cross-Cutting / Infra | Manifest, Vite, Apache, MySQL, Logs | `MOB-291`–`300` | `WEB-293`–`300` | `SEC-081`–`108`, `201`–`276` | `PERF-211`–`300` | `secret_pattern_scan.py`, `android_manifest_audit.py`, `header_cors_checker.py` |
