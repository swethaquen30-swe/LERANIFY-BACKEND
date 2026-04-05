<?php
header("Content-Type: application/json");
include_once "config.php";

/* Read input once */
$raw = file_get_contents("php://input");
$data = json_decode($raw, true);
if (!is_array($data)) {
    $data = $_POST;
}

/* Inputs */
$email = trim($data['email'] ?? '');
$password = trim($data['password'] ?? '');
$debug = !empty($data['debug']) || (!empty($_GET['debug']) && $_GET['debug']);

/* Validate required fields */
if ($email === '' || $password === '') {
    echo json_encode([
        "status" => false,
        "message" => "Email and password required"
    ]);
    exit;
}

/* Debug log */
if ($debug) {
    error_log("LOGIN DEBUG: incoming email={$email}");
}

/* Fetch user by email ONLY */
$sql = "SELECT id, password, role FROM users WHERE email = ?";
$stmt = $conn->prepare($sql);
$stmt->bind_param("s", $email);
$stmt->execute();
$result = $stmt->get_result();

if ($result->num_rows !== 1) {
    echo json_encode([
        "status" => false,
        "message" => $debug ? "Email not found" : "Invalid credentials",
        "debug" => $debug
    ]);
    exit;
}

$user = $result->fetch_assoc();
// Trim stored values to avoid accidental whitespace issues
$dbPassword = trim($user['password'] ?? '');
$dbRole = trim($user['role'] ?? '');

// If client provided a role, check it case-insensitively
$roleProvided = isset($data['role']) ? trim($data['role']) : '';
if ($roleProvided !== '' && strcasecmp($roleProvided, $dbRole) !== 0) {
    error_log("LOGIN DEBUG: role mismatch - provided='" . $roleProvided . "', db='" . $dbRole . "'");
    echo json_encode([
        "status" => false,
        "message" => $debug ? "Role does not match account" : "Invalid credentials",
        "debug" => $debug ? ["db_role" => $dbRole] : $debug
    ]);
    exit;
}

// Verify password (supports bcrypt, plain text, and legacy MD5). Auto-upgrade plain/MD5 to bcrypt after successful login.
$pwOk = false;
$pwMethod = 'unknown';
$isBcrypt = preg_match('/^\$2[aby]\$/', $dbPassword) === 1;
if ($dbPassword !== '') {
    // bcrypt
    if ($isBcrypt && password_verify($password, $dbPassword)) {
        $pwOk = true;
        $pwMethod = 'bcrypt';
    }
    // plain text
    else if ($password === $dbPassword) {
        $pwOk = true;
        $pwMethod = 'plain';
    }
    // legacy MD5
    else if (preg_match('/^[a-f0-9]{32}$/i', $dbPassword) && md5($password) === strtolower($dbPassword)) {
        $pwOk = true;
        $pwMethod = 'md5';
    }
}

if (!$pwOk) {
    error_log("LOGIN DEBUG: password mismatch for user id " . $user['id'] . " role=" . $dbRole . " bcrypt=" . ($isBcrypt ? "yes" : "no") . " db_pw_preview=" . substr($dbPassword, 0, 12));
    echo json_encode([
        "status" => false,
        "message" => $debug ? "Password mismatch" : "Invalid credentials",
        "debug" => $debug ? ["db_role" => $dbRole, "is_bcrypt" => $isBcrypt, "db_pw_preview" => substr($dbPassword, 0, 12)] : $debug
    ]);
    exit;
}

// On successful legacy login, upgrade to bcrypt for better security
if ($pwMethod === 'plain' || $pwMethod === 'md5') {
    try {
        $newHash = password_hash($password, PASSWORD_BCRYPT);
        $stmtUpdate = $conn->prepare("UPDATE users SET password = ? WHERE id = ?");
        if ($stmtUpdate) {
            $stmtUpdate->bind_param("si", $newHash, $user['id']);
            $stmtUpdate->execute();
            $stmtUpdate->close();
            error_log("LOGIN DEBUG: upgraded password hash for user id " . $user['id'] . " from " . $pwMethod . " to bcrypt");
        }
    } catch (Exception $e) {
        error_log("LOGIN DEBUG: failed to upgrade password hash for user id " . $user['id'] . ": " . $e->getMessage());
    }
}

// Success
error_log("LOGIN DEBUG: success for user id " . $user['id'] . " (role=" . $dbRole . ")");
$response = [
    "status" => true,
    "message" => "Login successful",
    "role" => $user['role'],
    "user_id" => $user['id']
];
if ($debug) $response['debug'] = ["db_role" => $dbRole];

echo json_encode($response);
exit;
