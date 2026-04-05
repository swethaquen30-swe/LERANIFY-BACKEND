<?php
header("Content-Type: application/json");
include "config.php";

$date = $_GET['date'] ?? '';
if (empty($date)) {
    echo json_encode([
        "success" => false,
        "message" => "Missing date"
    ]);
    exit;
}

$sql = "SELECT student_id, status FROM attendance WHERE attendance_date = ?";
$stmt = $conn->prepare($sql);
$stmt->bind_param("s", $date);
$stmt->execute();
$result = $stmt->get_result();

$attendance = [];
while ($row = $result->fetch_assoc()) {
    $attendance[] = $row;
}

echo json_encode([
    "success" => true,
    "attendance" => $attendance
]);
