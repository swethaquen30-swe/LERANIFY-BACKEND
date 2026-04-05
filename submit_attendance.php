<?php
header("Content-Type: application/json");
include("config.php");

// Read JSON input
$data = json_decode(file_get_contents("php://input"), true);

// ✅ Validate main fields
if (
    empty($data['staff_id']) ||
    empty($data['attendance_date']) ||
    empty($data['attendance']) ||
    !is_array($data['attendance'])
) {
    echo json_encode([
        "success" => false,
        "message" => "Missing required fields: staff_id, attendance_date or attendance"
    ]);
    exit;
}

$staff_id = (int)$data['staff_id'];
$class_name = isset($data['class_name']) ? $data['class_name'] : '';
$attendance_date = $data['attendance_date'];

$conn->begin_transaction();

try {

    // ✅ STEP 1: Remove existing attendance for same class & date (if class empty, remove by date)
    if (empty($class_name)) {
        $delete = $conn->prepare("DELETE FROM attendance WHERE attendance_date = ?");
        $delete->bind_param("s", $attendance_date);
    } else {
        $delete = $conn->prepare("DELETE FROM attendance WHERE class_name = ? AND attendance_date = ?");
        $delete->bind_param("ss", $class_name, $attendance_date);
    }
    $delete->execute();
    $delete->close();

    // ✅ STEP 2: Insert new attendance (validate students & normalize statuses)
    $insert = $conn->prepare(
        "INSERT INTO attendance 
        (student_id, staff_id, class_name, attendance_date, status)
        VALUES (?, ?, ?, ?, ?)"
    );

    $inserted_count = 0;
    $inserted_ids = array();
    $total_present = 0;
    $total_absent = 0;

    foreach ($data['attendance'] as $record) {

        if (
            empty($record['student_id']) ||
            !isset($record['status'])
        ) {
            throw new Exception("Invalid student attendance data");
        }

        $student_id = (int)$record['student_id'];
        $status_raw = $record['status'];

        // Normalize status to P / A
        $s = strtolower(trim($status_raw));
        if ($s === 'p' || $s === 'present') {
            $status_db = 'P';
            $total_present++;
        } else if ($s === 'a' || $s === 'absent') {
            $status_db = 'A';
            $total_absent++;
        } else {
            throw new Exception("Invalid status for student ID $student_id: $status_raw");
        }

        // Verify student exists and is a Student
        $userStmt = $conn->prepare("SELECT id, class_name FROM users WHERE id = ? AND LOWER(role) = 'student'");
        $userStmt->bind_param("i", $student_id);
        $userStmt->execute();
        $userResult = $userStmt->get_result();
        if ($userResult->num_rows == 0) {
            $userStmt->close();
            throw new Exception("Student not found: ID $student_id");
        }
        $userRow = $userResult->fetch_assoc();
        $userStmt->close();

        // If class_name was empty in request, use student's stored class_name for the inserted row
        $insert_class = $class_name;
        if (empty($insert_class)) {
            $insert_class = $userRow['class_name'] ?? '';
        }

        $insert->bind_param(
            "iisss",
            $student_id,
            $staff_id,
            $insert_class,
            $attendance_date,
            $status_db
        );

        $insert->execute();
        $inserted_count++;
        $inserted_ids[] = $conn->insert_id;
    }

    $insert->close();
    $conn->commit();

    echo json_encode([
        "success" => true,
        "message" => "Attendance submitted successfully",
        "inserted_count" => $inserted_count,
        "inserted_ids" => $inserted_ids,
        "summary" => [
            "total_present" => $total_present,
            "total_absent" => $total_absent
        ]
    ]);

} catch (Exception $e) {

    $conn->rollback();

    echo json_encode([
        "success" => false,
        "message" => $e->getMessage()
    ]);
}
