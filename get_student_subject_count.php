<?php
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");

require_once "config.php";

if (!isset($_GET['student_id'])) {
    echo json_encode([
        "success" => false,
        "message" => "student_id is required"
    ]);
    exit;
}

$student_id = intval($_GET['student_id']);

/**
 * Step 1: Get student's class_name
 */
$stmt = $conn->prepare(
    "SELECT class_name FROM users WHERE id = ? AND role = 'Student'"
);

if (!$stmt) {
    echo json_encode([
        "success" => false,
        "sql_error" => $conn->error
    ]);
    exit;
}

$stmt->bind_param("i", $student_id);
$stmt->execute();
$result = $stmt->get_result();

if ($result->num_rows === 0) {
    echo json_encode([
        "success" => false,
        "message" => "Student not found"
    ]);
    exit;
}

$row = $result->fetch_assoc();
$class_name = $row['class_name'];

$stmt->close();

/**
 * Step 2: Count subjects for that class
 */
$stmt2 = $conn->prepare(
    "SELECT COUNT(*) AS subject_count FROM subjects WHERE class_name = ?"
);

if (!$stmt2) {
    echo json_encode([
        "success" => false,
        "sql_error" => $conn->error
    ]);
    exit;
}

$stmt2->bind_param("s", $class_name);
$stmt2->execute();
$result2 = $stmt2->get_result();
$countRow = $result2->fetch_assoc();

$stmt2->close();

/**
 * Final response
 */
echo json_encode([
    "success" => true,
    "student_id" => $student_id,
    "class_name" => $class_name,
    "subject_count" => (int)$countRow['subject_count']
]);
