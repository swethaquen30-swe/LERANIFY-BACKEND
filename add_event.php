<?php
include("config.php");

$data = json_decode(file_get_contents("php://input"), true);

if (
    empty($data['title']) ||
    empty($data['event_date']) ||
    empty($data['type']) ||
    empty($data['created_by'])
) {
    echo json_encode([
        "success" => false,
        "message" => "Missing required fields"
    ]);
    exit();
}

$title = $data['title'];
$description = $data['description'] ?? "";
$event_date = $data['event_date'];
$type = $data['type'];
$created_by = $data['created_by'];

$stmt = $conn->prepare(
    "INSERT INTO events_holidays (title, description, event_date, type, created_by)
     VALUES (?, ?, ?, ?, ?)"
);

$stmt->bind_param(
    "ssssi",
    $title,
    $description,
    $event_date,
    $type,
    $created_by
);

if ($stmt->execute()) {
    echo json_encode([
        "success" => true,
        "message" => "Event added successfully"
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
