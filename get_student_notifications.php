<?php
header("Content-Type: application/json");
include "config.php";

if (!isset($_GET['student_id'])) {
    echo json_encode([
        "success" => false,
        "message" => "student_id is required"
    ]);
    exit;
}

$student_id = intval($_GET['student_id']);


// 1️⃣ Get student's class_name
$studentQuery = $conn->prepare(
    "SELECT class_name FROM users WHERE id = ? AND role = 'Student'"
);

$studentQuery->bind_param("i", $student_id);
$studentQuery->execute();
$studentResult = $studentQuery->get_result();

if ($studentResult->num_rows === 0) {
    echo json_encode([
        "success" => false,
        "message" => "Student not found"
    ]);
    exit;
}

$student = $studentResult->fetch_assoc();
$class_name = $student['class_name'];


// 2️⃣ Get notifications
$sql = "
    SELECT id, title, message, created_at
    FROM announcements
    WHERE 
        target_role IN ('student', 'all')
        AND (class_name IS NULL OR class_name = ?)
    ORDER BY created_at DESC
";

$stmt = $conn->prepare($sql);

// 🔴 If prepare fails, show SQL error (VERY IMPORTANT)
if (!$stmt) {
    echo json_encode([
        "success" => false,
        "sql_error" => $conn->error
    ]);
    exit;
}

$stmt->bind_param("s", $class_name);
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
