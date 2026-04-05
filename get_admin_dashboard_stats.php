<?php
header("Content-Type: application/json");
include "config.php";

$response = [
    "success" => false,
    "total_students" => 0,
    "total_staff" => 0,
    "total_events" => 0,
    "total_attendance" => 0
];

// Total Students
$studentsQuery = $conn->query(
    "SELECT COUNT(*) AS total FROM users WHERE role = 'Student'"
);
if ($studentsQuery) {
    $response["total_students"] = $studentsQuery->fetch_assoc()["total"];
}

// Total Staff
$staffQuery = $conn->query(
    "SELECT COUNT(*) AS total FROM users WHERE role = 'Staff'"
);
if ($staffQuery) {
    $response["total_staff"] = $staffQuery->fetch_assoc()["total"];
}

// Total Events / Holidays
$eventsQuery = $conn->query(
    "SELECT COUNT(*) AS total FROM events_holidays"
);
if ($eventsQuery) {
    $response["total_events"] = $eventsQuery->fetch_assoc()["total"];
}

// Total Attendance Records
$attendanceQuery = $conn->query(
    "SELECT COUNT(*) AS total FROM attendance"
);
if ($attendanceQuery) {
    $response["total_attendance"] = $attendanceQuery->fetch_assoc()["total"];
}

$response["success"] = true;
echo json_encode($response);
