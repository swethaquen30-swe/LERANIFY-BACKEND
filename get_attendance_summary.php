<?php
header("Content-Type: application/json");
include "config.php";

$class_name = $_GET['class_name'] ?? '';
date_default_timezone_set('UTC');
$date = $_GET['date'] ?? date('Y-m-d');

// Count present and absent including both 'P'/'A' and 'present'/'absent' (case-insensitive)
if (trim($class_name) === '') {
    $sql = "SELECT 
            SUM(CASE WHEN LOWER(status) IN ('p','present') THEN 1 ELSE 0 END) AS present,
            SUM(CASE WHEN LOWER(status) IN ('a','absent') THEN 1 ELSE 0 END) AS absent
        FROM attendance
        WHERE attendance_date = ?";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param("s", $date);
    $stmt->execute();
    $result = $stmt->get_result();
} else {
    $sql = "SELECT 
            SUM(CASE WHEN LOWER(status) IN ('p','present') THEN 1 ELSE 0 END) AS present,
            SUM(CASE WHEN LOWER(status) IN ('a','absent') THEN 1 ELSE 0 END) AS absent
        FROM attendance
        WHERE class_name = ? AND attendance_date = ?";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param("ss", $class_name, $date);
    $stmt->execute();
    $result = $stmt->get_result();
}

$present = 0;
$absent = 0;
if ($row = $result->fetch_assoc()) {
    $present = (int)$row['present'];
    $absent = (int)$row['absent'];
}

echo json_encode([
    "success" => true,
    "present" => $present,
    "absent" => $absent
]);
