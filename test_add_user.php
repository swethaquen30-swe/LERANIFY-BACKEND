<?php
header("Content-Type: application/json");
include "config.php";

// Test data
$testData = [
    "role" => "Student",
    "full_name" => "Test Student",
    "email" => "test.student@example.com",
    "password" => "password123",
    "phone" => "9876543210",
    "gender" => "Male",
    "date_of_joining" => "2025-12-26",
    "class_name" => "10-A"
];

// Simulate the add_user.php logic
$data = $testData;

if (
    empty($data['role']) ||
    empty($data['full_name']) ||
    empty($data['email']) ||
    empty($data['password'])
) {
    echo json_encode([
        "success" => false,
        "message" => "Missing required fields"
    ]);
    exit();
}

$hashed_password = $data['password'];
$phone = $data['phone'] ?? null;
$gender = $data['gender'] ?? null;
$date_of_joining = $data['date_of_joining'] ?? null;
$class_name = null;
$subject = null;

if ($data['role'] === "Student") {
    if (empty($data['class_name'])) {
        echo json_encode([
            "success" => false,
            "message" => "class_name is required for Student"
        ]);
        exit();
    }
    $class_name = $data['class_name'];
} else if ($data['role'] === "Staff") {
    if (empty($data['subject'])) {
        echo json_encode([
            "success" => false,
            "message" => "subject is required for Staff"
        ]);
        exit();
    }
    $subject = $data['subject'];
} else {
    echo json_encode([
        "success" => false,
        "message" => "Invalid role"
    ]);
    exit();
}

$stmt = $conn->prepare(
    "INSERT INTO users
    (role, full_name, email, phone, password, gender, date_of_joining, class_name, subject)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
);

$stmt->bind_param(
    "sssssssss",
    $data['role'],
    $data['full_name'],
    $data['email'],
    $phone,
    $hashed_password,
    $gender,
    $date_of_joining,
    $class_name,
    $subject
);

if ($stmt->execute()) {
    echo json_encode([
        "success" => true,
        "message" => "User added successfully",
        "user_id" => $stmt->insert_id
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
