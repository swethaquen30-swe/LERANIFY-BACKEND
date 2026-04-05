<?php
include("config.php");
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");

// Optional filters: user_id (int) and role (STAFF/STUDENT)
$user_id = isset($_GET['user_id']) ? (int)$_GET['user_id'] : null;
$role = isset($_GET['role']) ? strtoupper(trim($_GET['role'])) : null;
error_log('get_messages: user_id=' . ($user_id !== null ? $user_id : 'NULL') . ' role=' . ($role !== null ? $role : 'NULL') . ' raw_query=' . $_SERVER['QUERY_STRING']);

// Ensure recipient columns exist - (no harm if already present)
$check = $conn->query("SHOW COLUMNS FROM community_messages LIKE 'recipient_role'");
if ($check && $check->num_rows === 0) {
    $conn->query("ALTER TABLE community_messages ADD COLUMN recipient_role VARCHAR(20) NULL AFTER sender_role");
}
$check = $conn->query("SHOW COLUMNS FROM community_messages LIKE 'recipient_id'");
if ($check && $check->num_rows === 0) {
    $conn->query("ALTER TABLE community_messages ADD COLUMN recipient_id INT NULL AFTER recipient_role");
}

// Build a WHERE clause to include messages that are:
// - sent to ALL (recipient_role = 'ALL' or NULL)
// - sent to the caller's role (recipient_role = $role)
// - sent to the caller specifically (recipient_id = $user_id)
// - messages the caller sent (sender_id = $user_id)
$where = "(recipient_role IS NULL OR recipient_role = '' OR recipient_role = 'ALL')";
$params = [];
$types = "";

if ($role !== null) {
    $where .= " OR recipient_role = ?";
    $types .= "s";
    $params[] = $role;
}
if ($user_id !== null && $user_id > 0) {
    $where .= " OR recipient_id = ? OR sender_id = ?";
    $types .= "ii";
    $params[] = $user_id;
    $params[] = $user_id;
}

$sql = "SELECT id AS message_id, sender_id, sender_role, recipient_role, recipient_id, message, created_at
        FROM community_messages
        WHERE ($where)
        ORDER BY id ASC";

$stmt = $conn->prepare($sql);
if (!$stmt) {
    echo json_encode(["success" => false, "message" => $conn->error]);
    exit();
}

if (!empty($params)) {
    $bindNames = array();
    $bindNames[] = $types;
    for ($i = 0; $i < count($params); $i++) {
        $bindNames[] = &$params[$i];
    }
    call_user_func_array(array($stmt, 'bind_param'), $bindNames);
}

$stmt->execute();
$result = $stmt->get_result();

$messages = [];
while ($row = $result->fetch_assoc()) {
    $messages[] = [
        "message_id" => (int)$row['message_id'],
        "sender_id" => (int)$row['sender_id'],
        "sender_role" => $row['sender_role'],
        "recipient_role" => $row['recipient_role'],
        "recipient_id" => (isset($row['recipient_id']) && $row['recipient_id'] !== null) ? (int)$row['recipient_id'] : null,
        "message" => $row['message'],
        "created_at" => $row['created_at']
    ];
} 

$response = [
    "success" => true,
    "messages" => $messages
];

// If debug is requested, return the SQL and binding info to help diagnose filtering
if (!empty($_GET['debug'])) {
    $response['debug'] = [
        'sql' => $sql,
        'params' => (!empty($params) ? $params : null),
        'count' => count($messages)
    ];
}

echo json_encode($response);

$stmt->close();
$conn->close();
?>
