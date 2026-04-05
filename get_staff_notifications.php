<?php
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");

include "config.php";

// Optional: staff_id (future use)
$staff_id = isset($_GET['staff_id']) ? intval($_GET['staff_id']) : 0;

$sql = "
    SELECT id, title, message, created_at
    FROM announcements
    WHERE target_role IN ('staff', 'all')
    ORDER BY created_at DESC
";

$stmt = $conn->prepare($sql);

if (!$stmt) {
    echo json_encode([
        "success" => false,
        "error" => $conn->error
    ]);
    exit;
}

$stmt->execute();
$result = $stmt->get_result();

$notifications = [];

while ($row = $result->fetch_assoc()) {
    $notifications[] = $row;
}

echo json_encode([
    "success" => true,
    "notifications" => $notifications
]);
