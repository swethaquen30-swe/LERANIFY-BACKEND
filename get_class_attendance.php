<?php
header("Content-Type: application/json");
include "config.php";

$class_name = $_GET['class_name'] ?? '';
$date = $_GET['date'] ?? '';

if (empty($class_name) || empty($date)) {
    echo json_encode([
        "success" => false,
        "message" => "Missing class_name or date"
    ]);
    exit;
}

$sql = "
SELECT 
    a.student_id,
    u.full_name,
    a.status,
    a.attendance_date
FROM attendance a
JOIN users u ON a.student_id = u.id
WHERE a.class_name = ?
AND a.attendance_date = ?
ORDER BY u.full_name
";

$stmt = $conn->prepare($sql);
$stmt->bind_param("ss", $class_name, $date);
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
