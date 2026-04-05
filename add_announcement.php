<?php
include("config.php");

$data = json_decode(file_get_contents("php://input"), true);

// Validation
if (
    empty($data['title']) ||
    empty($data['message']) ||
    empty($data['send_to']) ||
    empty($data['created_by'])
) {
    echo json_encode([
        "success" => false,
        "message" => "Missing required fields"
    ]);
    exit();
}

$title = $data['title'];
$message = $data['message'];
$send_to = $data['send_to'];
$created_by = $data['created_by'];

$is_scheduled = isset($data['is_scheduled']) ? $data['is_scheduled'] : 0;
$scheduled_at = isset($data['scheduled_at']) ? $data['scheduled_at'] : null;

$stmt = $conn->prepare(
    "INSERT INTO announcements
     (title, message, send_to, is_scheduled, scheduled_at, created_by)
     VALUES (?, ?, ?, ?, ?, ?)"
);

$stmt->bind_param(
    "sssisi",
    $title,
    $message,
    $send_to,
    $is_scheduled,
    $scheduled_at,
    $created_by
);

if ($stmt->execute()) {
    echo json_encode([
        "success" => true,
        "message" => "Announcement sent successfully"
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
