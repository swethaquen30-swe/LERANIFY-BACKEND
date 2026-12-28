# Batch B — Proposed 17-File Change Review (NOT Yet Applied)

**Disk Verification Status:** **0 of 19 files modified on disk** (`CHANGED=0 UNCHANGED=19`).  
Verified against SHA-256 backups in `testing/backups/batchB_fixes_20261228/SHA256_MANIFEST.json`.  
Spot checks confirmed original code remains intact on disk:
- `ApiClient.java:20` still has 11 leading spaces.
- `login.php:15` still has `$debug = !empty(...)`.
- `learnify-web/src/App.tsx` has no `lazy(` calls.
- `get_my_class.php:105,172` still have `INSERT INTO student_classes`.

> **Also excluded from this 17-file proposal (previously denied/canceled):** `ScoreActivity.java` (`MOB-275`/`SEC-276`) and `AndroidManifest.xml` (`UNLOG-03` `allowBackup="false"`). Mention explicitly if you want either included.

---

## Summary Table — All 17 Proposed Files

| # | File | Defect / Test IDs | API / Auth / DB Impact | Risk |
|---:|---|---|---|---|
| 1 | `login.php` | `DEF-010` (`SEC-001..006, 011, 012, 016, 018, 021, 023, 034`) | **Auth (Safe):** Keeps bcrypt/legacy upgrade & exact `{status, message, role, user_id}` success payload; removes `?debug=1`, `db_pw_preview`, `db_role`, `is_bcrypt` leaks; adds `is_string()` + max-len (`254`/`4096`). | Low |
| 2 | `upload_study_material.php` | `DEF-011`, `DEF-040` (`SEC-179, 180, 183, 187, 193, 195`) | **API / Disk / DB:** Rejects non-PDF MIME/magic-bytes, `>10 MB`, upload errors with HTTP `400`; randomizes filename to `bin2hex(random_bytes(16)).pdf`; `unlink()` on DB error. Valid PDFs keep identical success JSON. | Low |
| 3 | `get_my_class.php` | `DEF-014`, `DEF-028` (`MOB-221, 224, SEC-070, 216, 281`) | **API / DB:** Removes duplicate `$stmt3->bind_param()` after `$stmt3->close()` (fixes fatal HTTP `500`!) and removes both `INSERT INTO student_classes` side effects from `GET`. | Low (unmapped students won't auto-insert on GET) |
| 4 | `add_fee.php` | `DEF-034` (`MOB-105, 106, SEC-285, 286`) | **API / DB:** Adds numeric validation (`total_amount > 0`, `0 <= pending_amount <= total_amount`); hides raw `$stmt->error`. | Low |
| 5 | `add_event.php` | `UNLOG-05` (`SEC-291`) | **API / DB:** Enforces `type` in `['Event','Holiday']`, `YYYY-MM-DD` date check, casts `created_by` to `(int)`, hides raw `$stmt->error`. | Low |
| 6 | `add_announcement.php` | `UNLOG-05` (`SEC-292`) | **API / DB:** Enforces `send_to` in `['Student','Staff','Both','All','Students']`, casts `created_by`/`is_scheduled` to `(int)`, hides raw `$stmt->error`. | Low |
| 7 | `save_quiz_result.php` | `UNLOG-05` (`SEC-293`) | **API / DB:** Enforces `total_questions > 0`, `0 <= correct_answers <= total_questions`, `0 <= score <= 100`. | Low |
| 8 | `delete_user.php` | `UNLOG-05` (`SEC-299`) | **API / DB:** Blocks deleting the last remaining `Admin` account (`HTTP 400`); hides raw `$stmt->error`. | Low |
| 9 | `start_quiz.php` | `UNLOG-04` (`SEC-173`) | **API:** Logs upstream `curl_error` and non-200 body server-side instead of leaking raw Django responses to clients; returns clean HTTP `502`/status. | Low |
| 10 | `submit_quiz.php` | `UNLOG-04` (`SEC-173`) | **API:** Same sanitization as `start_quiz.php` for upstream quiz submission errors. | Low |
| 11 | `learnify-web/src/App.tsx` | `DEF-018` (`PERF-239, 240, 241`) | **UI Build Only:** Converts 20 eager page imports to `React.lazy()` + `<Suspense>` fallback. Zero API/auth/DB change. | Low |
| 12 | `ApiClient.java` | `DEF-002` (`MOB-022, SEC-253`) | **Android Network:** Trims 11 leading spaces in `BASE_URL` (keeps exact same ngrok URL). | Very Low |
| 13 | `AdminDashboardActivity.java` | `DEF-015` (`MOB-032, SEC-033, 258`) | **Android Auth:** Clears `learnify_prefs` + adds `FLAG_ACTIVITY_CLEAR_TASK` on logout. | Very Low |
| 14 | `StudentDashboardActivity.java` | `DEF-015` (`MOB-033, SEC-033, 259`) | **Android Auth:** Replaces dummy hardcoded `userRole="student"` with `prefs.getString("role","")` check (allows empty for backward compatibility, rejects non-student) + clears `learnify_prefs` on logout. | Low |
| 15 | `StaffDashboardActivity.java` | `DEF-015` (`MOB-034, 218, SEC-033`) | **Android Auth:** Clears `learnify_prefs` + adds `FLAG_ACTIVITY_CLEAR_TASK` on logout. | Very Low |
| 16 | `StaffProfileActivity.java` | `DEF-033` (`MOB-165`) | **Android Nav:** Adds missing `nav_staff_chat` branch routing to `CommunityChatActivity` with `ROLE="STAFF"`. | Very Low |
| 17 | `AiQuizActivity.java` | `MOB-276` | **Android Nav:** Passes `.putExtra("ROLE", "STUDENT")` when bottom nav opens `CommunityChatActivity`. | Very Low |

---

## Per-File Proposed Diffs & Regression Tests

### 1. `C:\xampp\htdocs\Learnify\login.php`
- **Fixes:** `DEF-010` (`SEC-001..006, 011, 012, 016, 018, 021, 023, 034`) — disables debug info disclosure & adds type/length checks without changing login success contract.
- **Note:** Keeps legacy MD5/plain auto-upgrade so existing accounts are not locked out.
- **Regression:** `php -l`; isolated `learnify_test_db` tests (valid bcrypt login, wrong password, `?debug=1`, non-string email/password array, >4096-byte password).
```diff
- $email = trim($data['email'] ?? '');
- $password = trim($data['password'] ?? '');
- $debug = !empty($data['debug']) || (!empty($_GET['debug']) && $_GET['debug']);
+ $emailRaw = $data['email'] ?? '';
+ $passwordRaw = $data['password'] ?? '';
+ $email = is_string($emailRaw) ? trim($emailRaw) : '';
+ $password = is_string($passwordRaw) ? trim($passwordRaw) : '';
+ $debug = false;
- if ($email === '' || $password === '') {
-     echo json_encode(["status" => false, "message" => "Email and password required"]);
+ if ($email === '' || $password === '' || strlen($email) > 254 || strlen($password) > 4096) {
+     echo json_encode(["status" => false, "message" => "Invalid credentials"]);
      exit;
  }
- // Removes $debug branch returning "Email not found", "Role does not match",
- // "Password mismatch", db_role, is_bcrypt, db_pw_preview from JSON and error_log.
+ // All failures return generic {"status": false, "message": "Invalid credentials"}
+ // Role input guarded with is_string($data['role']).
```

### 2. `C:\xampp\htdocs\Learnify\upload_study_material.php`
- **Fixes:** `DEF-011`, `DEF-040` (`SEC-179, 180, 183, 187, 193, 195`).
- **Regression:** `php -l`; isolated `learnify_test_db` tests: valid PDF accepted, `.php` renamed `.pdf` rejected (`400`), `>10 MB` rejected (`400`), DB failure unlinks temp file.
```diff
  $file = $_FILES['pdf'];
+ if (!isset($file['error']) || $file['error'] !== UPLOAD_ERR_OK) { /* HTTP 400 */ }
+ $maxBytes = 10 * 1024 * 1024;
+ if (!isset($file['size']) || $file['size'] <= 0 || $file['size'] > $maxBytes) { /* HTTP 400 */ }
  $ext = strtolower(pathinfo($file['name'], PATHINFO_EXTENSION));
  if ($ext !== 'pdf') { /* HTTP 400 Only PDF allowed */ }
+ // Read first 5 bytes -> require '%PDF-'
+ // finfo_file(FILEINFO_MIME_TYPE) -> require 'application/pdf'
- $filename = time() . "_" . basename($file['name']);
+ $filename = bin2hex(random_bytes(16)) . ".pdf";
  ...
  } else {
+     @unlink($targetPath);
+     http_response_code(500);
      echo json_encode(["success" => false, "message" => "Database error"]);
  }
```

### 3. `C:\xampp\htdocs\Learnify\get_my_class.php`
- **Fixes:** `DEF-014`, `DEF-028` (`MOB-221, 224, SEC-070, 216, 281`).
- **Regression:** `php -l`; live read-only GET on mapped student + isolated `learnify_test_db` test verifying `student_classes` row count does NOT change on GET and HTTP `200` JSON returned (no `mysqli_stmt already closed` 500).
```diff
- // Lines 98-112: INSERT INTO student_classes (...) inside GET LIKE branch  [REMOVED]
- // Lines 132-154: duplicate $stmt3->bind_param() after $stmt3->close()       [REMOVED — caused HTTP 500]
- // Lines 164-179: INSERT INTO student_classes (...) inside GET norm branch   [REMOVED]
```

### 4. `C:\xampp\htdocs\Learnify\add_fee.php`
- **Fixes:** `DEF-034` (`MOB-105, 106, SEC-285, 286`).
- **Regression:** `php -l`; isolated `learnify_test_db`: negative total (`400`), pending > total (`400`), non-numeric (`400`), valid fee (`200`).
```diff
+ if (!is_numeric($data['total_amount']) || !is_numeric($data['pending_amount'])) { /* HTTP 400 */ }
+ $total_amount = (float)$data['total_amount'];
+ $pending_amount = (float)$data['pending_amount'];
+ if ($total_amount <= 0 || !is_finite($total_amount) || $pending_amount < 0 || !is_finite($pending_amount) || $pending_amount > $total_amount) { /* HTTP 400 */ }
- echo json_encode(["success" => false, "message" => $stmt->error]);
+ error_log("add_fee DB error: " . $stmt->error);
+ http_response_code(500);
+ echo json_encode(["success" => false, "message" => "Database error"]);
```

### 5. `C:\xampp\htdocs\Learnify\add_event.php`
- **Fixes:** `UNLOG-05` (`SEC-291`).
- **Regression:** `php -l`; isolated `learnify_test_db`: invalid type (`400`), invalid date (`400`), valid Event/Holiday (`200`).
```diff
+ if (!in_array($type, ['Event', 'Holiday'], true)) { /* HTTP 400 */ }
+ $dt = DateTime::createFromFormat('Y-m-d', $event_date);
+ if (!$dt || $dt->format('Y-m-d') !== $event_date) { /* HTTP 400 */ }
- echo json_encode(["success" => false, "message" => $stmt->error]);
+ error_log("add_event DB error: " . $stmt->error); http_response_code(500); echo json_encode(["success" => false, "message" => "Database error"]);
```

### 6. `C:\xampp\htdocs\Learnify\add_announcement.php`
- **Fixes:** `UNLOG-05` (`SEC-292`).
- **Regression:** `php -l`; isolated `learnify_test_db`: invalid `send_to` (`400`), valid `Student`/`Staff`/`Both`/`All` (`200`).
```diff
+ if (!in_array($send_to, ['Student', 'Staff', 'Both', 'All', 'Students'], true)) { /* HTTP 400 */ }
+ $is_scheduled = isset($data['is_scheduled']) ? (int)$data['is_scheduled'] : 0;
- echo json_encode(["success" => false, "message" => $stmt->error]);
+ error_log("add_announcement DB error: " . $stmt->error); http_response_code(500); echo json_encode(["success" => false, "message" => "Database error"]);
```

### 7. `C:\xampp\htdocs\Learnify\save_quiz_result.php`
- **Fixes:** `UNLOG-05` (`SEC-293`).
- **Regression:** `php -l`; unit/validation check on negative score, `correct > total`, `score > 100` (`400`).
```diff
+ if ($total_questions <= 0 || $correct_answers < 0 || $correct_answers > $total_questions || $score < 0 || $score > 100) {
+     http_response_code(400);
+     echo json_encode(["success" => false, "error" => "Quiz metric values out of valid range"]);
+     exit;
+ }
```

### 8. `C:\xampp\htdocs\Learnify\delete_user.php`
- **Fixes:** `UNLOG-05` (`SEC-299`).
- **Regression:** `php -l`; isolated `learnify_test_db`: deleting the sole Admin returns HTTP `400`; deleting a Student succeeds; DB error sanitized.
```diff
+ // Queries target role; if Admin and COUNT(LOWER(role)='admin') <= 1 -> HTTP 400 "Cannot delete the last Admin account"
- echo json_encode(["success" => false, "message" => $stmt->error]);
+ error_log("delete_user DB error: " . $stmt->error); http_response_code(500); echo json_encode(["success" => false, "message" => "Database error"]);
```

### 9. `C:\xampp\htdocs\Learnify\start_quiz.php`
- **Fixes:** `UNLOG-04` (`SEC-173`).
- **Regression:** `php -l`; invalid subject returns clean generic JSON error without Django raw body; valid start passes through unchanged.
```diff
- "message" => "Failed to connect to Django API", "curl_error" => $err
+ error_log("start_quiz upstream error: " . $err); http_response_code(502);
+ "message" => "Quiz service temporarily unavailable"
- "message" => "Django returned HTTP code " . $httpCode, "raw" => $response
+ error_log("start_quiz upstream HTTP " . $httpCode); http_response_code($httpCode >= 400 && $httpCode < 600 ? $httpCode : 502);
+ "message" => "Quiz service could not start the quiz"
```

### 10. `C:\xampp\htdocs\Learnify\submit_quiz.php`
- **Fixes:** `UNLOG-04` (`SEC-173`).
- **Regression:** `php -l`; upstream error returns clean generic JSON without raw body/curl error.
```diff
- "message" => "Curl error", "error" => curl_error($ch)
+ error_log("submit_quiz upstream error: " . curl_error($ch)); http_response_code(502);
+ "message" => "Quiz service temporarily unavailable"
- "message" => "Django API error", "status_code" => $httpCode, "response" => $response
+ error_log("submit_quiz upstream HTTP " . $httpCode); http_response_code($httpCode >= 400 && $httpCode < 600 ? $httpCode : 502);
+ "message" => "Quiz submission failed"
```

### 11. `C:\xampp\htdocs\Learnify\learnify-web\src\App.tsx`
- **Fixes:** `DEF-018` (`PERF-239, 240, 241`) — Vite JS chunk `528.47 kB` exceeds `500 kB`.
- **Regression:** `npm.cmd run build` (verify largest chunk `< 500 kB`) + Playwright Chromium suite (`298/298` mock mode).
```diff
- import DashboardPage from './pages/DashboardPage'; // ... (20 eager imports)
+ import { lazy, Suspense } from 'react';
+ const DashboardPage = lazy(() => import('./pages/DashboardPage')); // ... (20 lazy imports)
+ function RouteLoading() { return <div ... role="status">Loading…</div>; }
+ <Suspense fallback={<RouteLoading />}><Routes>...</Routes></Suspense>
```

### 12. `ApiClient.java`
- **Fixes:** `DEF-002` (`MOB-022, SEC-253`).
- **Regression:** Gradle `assembleDebug` + live API connectivity check (`get_quiz_subjects.php` HTTP `200`).
```diff
- private static String BASE_URL = "           https://superbrave-claviculate-shantell.ngrok-free.dev/Learnify/";
+ private static String BASE_URL = "https://superbrave-claviculate-shantell.ngrok-free.dev/Learnify/";
```

### 13. `AdminDashboardActivity.java`
- **Fixes:** `DEF-015` (`MOB-032, SEC-033, 258`).
- **Regression:** Gradle build + Admin logout test confirming `learnify_prefs.xml` cleared and back button cannot reopen dashboard.
```diff
  if (itemId == R.id.nav_admin_logout) {
-     startActivity(new Intent(this, LoginActivity.class));
+     getSharedPreferences("learnify_prefs", MODE_PRIVATE).edit().clear().apply();
+     Intent logoutIntent = new Intent(this, LoginActivity.class);
+     logoutIntent.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
+     startActivity(logoutIntent);
      finish();
      return true;
  }
```

### 14. `StudentDashboardActivity.java`
- **Fixes:** `DEF-015` (`MOB-033, SEC-033, 259`).
- **Regression:** Gradle build + Student dashboard open check + logout test confirming `learnify_prefs.xml` cleared.
```diff
- String userRole = "student";
- if (!"student".equals(userRole)) { ... finish(); return; }
+ SharedPreferences rolePrefs = getSharedPreferences("learnify_prefs", MODE_PRIVATE);
+ String userRole = rolePrefs.getString("role", "");
+ if (!userRole.isEmpty() && !"student".equalsIgnoreCase(userRole)) {
+     Toast.makeText(this, "Access denied — students only.", Toast.LENGTH_SHORT).show();
+     startActivity(new Intent(this, LoginActivity.class));
+     finish();
+     return;
+ }
  ...
  logoutIcon.setOnClickListener(v -> {
+     getSharedPreferences("learnify_prefs", MODE_PRIVATE).edit().clear().apply();
      Intent intent = new Intent(StudentDashboardActivity.this, LoginActivity.class);
-     intent.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_NEW_TASK);
+     intent.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
      startActivity(intent);
      finish();
  });
```

### 15. `StaffDashboardActivity.java`
- **Fixes:** `DEF-015` (`MOB-034, 218, SEC-033`).
- **Regression:** Gradle build + Staff logout test confirming `learnify_prefs.xml` cleared.
```diff
  logoutIcon.setOnClickListener(v -> {
+     getSharedPreferences("learnify_prefs", MODE_PRIVATE).edit().clear().apply();
      Intent intent = new Intent(StaffDashboardActivity.this, LoginActivity.class);
-     intent.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_NEW_TASK);
+     intent.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
      startActivity(intent);
      finish();
  });
```

### 16. `StaffProfileActivity.java`
- **Fixes:** `DEF-033` (`MOB-165`).
- **Regression:** Gradle build + live Staff Profile → Chat tab navigation test.
```diff
+ else if (id == R.id.nav_staff_chat) {
+     startActivity(new Intent(this, CommunityChatActivity.class).putExtra("ROLE", "STAFF"));
+     finish();
+     return true;
+ }
```

### 17. `AiQuizActivity.java`
- **Fixes:** `MOB-276`.
- **Regression:** Gradle build + live Student AI Quiz → Community Chat tab navigation check.
```diff
- startActivity(new Intent(this, CommunityChatActivity.class));
+ startActivity(new Intent(this, CommunityChatActivity.class).putExtra("ROLE", "STUDENT"));
```
