<?php
include("config.php");
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");

$rawBody = file_get_contents("php://input");
$data = json_decode($rawBody, true);
// Debug: log content-type and raw body when needed (helps diagnose mobile vs web callers)
error_log("send_message: CONTENT_TYPE=" . (isset($_SERVER['CONTENT_TYPE']) ? $_SERVER['CONTENT_TYPE'] : 'none'));
error_log("send_message: raw body=" . ($rawBody !== null ? $rawBody : ''));

// If JSON decode failed, accept form-encoded fallback (some clients may post urlencoded)
if (!is_array($data) || empty($data)) {
    parse_str($rawBody, $parsed);
    if (!empty($parsed)) {
        $data = $parsed;
        error_log('send_message: parsed form data fallback: ' . json_encode($parsed));
    }
}

// If still empty, try $_POST superglobal as last resort
if (!is_array($data) || empty($data)) {
    $data = $_POST;
    error_log('send_message: used $_POST fallback: ' . json_encode($data));
}

$missing = [];
if (empty($data['sender_id'])) $missing[] = 'sender_id';
if (empty($data['sender_role'])) $missing[] = 'sender_role';
if (empty($data['message'])) $missing[] = 'message';

if (!empty($missing)) {
    error_log('send_message: missing fields: ' . implode(',', $missing));
    echo json_encode([
        "success" => false,
        "message" => "Missing required fields: " . implode(', ', $missing)
    ]);
    exit();
}

$sender_id = (int)$data['sender_id'];
$sender_role = strtoupper(trim($data['sender_role'])); // STUDENT / STAFF
$message = trim($data['message']);
$recipient_role = isset($data['recipient_role']) ? strtoupper(trim($data['recipient_role'])) : null;
$recipient_id = isset($data['recipient_id']) ? (int)$data['recipient_id'] : null;

// Log received request for debugging student send/receive issues
error_log('send_message: inserting message - sender_id=' . $sender_id . ' sender_role=' . $sender_role . ' recipient_role=' . ($recipient_role ?: 'NULL') . ' recipient_id=' . ($recipient_id ? $recipient_id : 'NULL') . ' message_len=' . strlen($message));

// Ensure schema supports recipient columns; add them if missing (safe to run multiple times)
$check = $conn->query("SHOW COLUMNS FROM community_messages LIKE 'recipient_role'");
if ($check && $check->num_rows === 0) {
    $conn->query("ALTER TABLE community_messages ADD COLUMN recipient_role VARCHAR(20) NULL AFTER sender_role");
}
$check = $conn->query("SHOW COLUMNS FROM community_messages LIKE 'recipient_id'");
if ($check && $check->num_rows === 0) {
    $conn->query("ALTER TABLE community_messages ADD COLUMN recipient_id INT NULL AFTER recipient_role");
}

// Build insert with optional columns
$cols = "sender_id, sender_role, message";
$placeholders = "?, ?, ?";
$types = "iss";
$params = [$sender_id, $sender_role, $message];

if ($recipient_role !== null) {
    $cols .= ", recipient_role";
    $placeholders .= ", ?";
    $types .= "s";
    $params[] = $recipient_role;
}
if ($recipient_id !== null && $recipient_id > 0) {
    $cols .= ", recipient_id";
    $placeholders .= ", ?";
    $types .= "i";
    $params[] = $recipient_id;
}

$sql = "INSERT INTO community_messages ($cols) VALUES ($placeholders)";
$stmt = $conn->prepare($sql);
if (!$stmt) {
    echo json_encode(["success" => false, "message" => $conn->error]);
    exit();
}

// bind params dynamically
$bindNames = array();
$bindNames[] = $types;
for ($i = 0; $i < count($params); $i++) {
    $bindNames[] = &$params[$i];
}
call_user_func_array(array($stmt, 'bind_param'), $bindNames);

if ($stmt->execute()) {
    $insertedId = $stmt->insert_id ?: $conn->insert_id;

    // Fetch the inserted message so the client can display it immediately
    $inserted = null;
    $s2 = $conn->prepare("SELECT id AS message_id, sender_id, sender_role, recipient_role, recipient_id, message, created_at FROM community_messages WHERE id = ? LIMIT 1");
    if ($s2) {
        $s2->bind_param('i', $insertedId);
        $s2->execute();
        $res2 = $s2->get_result();
        if ($res2 && $res2->num_rows > 0) {
            $inserted = $res2->fetch_assoc();
        }
        $s2->close();
    }

    echo json_encode([
        "success" => true,
        "message" => "Message sent",
        "message_id" => (int)$insertedId,
        "inserted" => $inserted
    ]);
} else {
    echo json_encode([
        "success" => false,
        "message" => $stmt->error
    ]);
}

$stmt->close();
$conn->close();
?>
