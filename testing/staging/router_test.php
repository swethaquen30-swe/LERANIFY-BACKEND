<?php
// Isolated staging router — STRICTLY connects to learnify_test_db ONLY.
// Zero writes to production learnify_db.
header("Content-Type: application/json");

$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$script = ltrim($path, '/');

// Allowlist of read/test PHP endpoints routed via isolated test DB
$allowed = [
    'ping.php', 'login.php', 'get_users.php', 'get_events.php',
    'get_announcements.php', 'get_fees.php', 'get_messages.php',
    'get_study_materials.php', 'get_my_subjects.php', 'get_my_class.php',
    'get_total_students.php', 'get_total_staff.php', 'get_total_events.php',
    'get_overall_attendance.php', 'get_admin_dashboard_stats.php',
    'add_fee.php', 'add_event.php', 'add_announcement.php', 'delete_user.php',
    'get_user_profile.php', 'get_staff_profile.php', 'submit_quiz.php', 'start_quiz.php', 'upload_study_material.php', 'save_quiz_result.php',
];

if (!in_array($script, $allowed, true)) {
    http_response_code(404);
    echo json_encode(["success" => false, "message" => "Not in staging allowlist"]);
    exit;
}

$target = 'C:\\xampp\\htdocs\\Learnify\\' . $script;
if (!is_file($target)) {
    http_response_code(404);
    echo json_encode(["success" => false, "message" => "Endpoint missing"]);
    exit;
}

// Create isolated connection to learnify_test_db ONLY (creds supplied via env, zero hardcoded secrets)
$dbUser = getenv('STAGING_DB_USER') ?: '';
$dbPass = getenv('STAGING_DB_PASS') ?: '';
$conn = new mysqli("localhost", $dbUser, $dbPass, "learnify_test_db");
if ($conn->connect_error) {
    http_response_code(500);
    echo json_encode(["success" => false, "message" => "Staging DB connect failed"]);
    exit;
}
$r = $conn->query("SELECT DATABASE()")->fetch_row();
if (!$r || $r[0] !== 'learnify_test_db') {
    http_response_code(500);
    echo json_encode(["success" => false, "message" => "ABORT: wrong DB"]);
    exit;
}

// Load endpoint source rewriting include("config.php") -> isolated $conn no-op
$src = file_get_contents($target);
$src = preg_replace('/\b(include|include_once|require|require_once)\s*\(?\s*["\']config\.php["\']\s*\)?\s*;/i', '// staging isolated $conn', $src);
$tmpDir = __DIR__ . DIRECTORY_SEPARATOR . '_tmp_eval';
if (!is_dir($tmpDir)) { mkdir($tmpDir, 0777, true); }
$tmpFile = $tmpDir . DIRECTORY_SEPARATOR . $script;
file_put_contents($tmpFile, $src);
chdir('C:\\xampp\\htdocs\\Learnify');
include $tmpFile;
