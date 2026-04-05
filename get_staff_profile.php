<?php
header("Content-Type: application/json");
include "config.php";

if (!isset($_GET['user_id'])) {
    echo json_encode([
        "success" => false,
        "message" => "Missing user_id"
    ]);
    exit;
}

$user_id = intval($_GET['user_id']);

$sql = "SELECT 
            id,
            full_name,
            email,
            phone,
            gender,
            date_of_joining,
            subject,
            role
        FROM users
        WHERE id = ? AND role = 'Staff'";

$stmt = $conn->prepare($sql);
$stmt->bind_param("i", $user_id);
$stmt->execute();
$result = $stmt->get_result();

if ($result->num_rows === 0) {
    echo json_encode([
        "success" => false,
        "message" => "Staff not found"
    ]);
    exit;
}

$staff = $result->fetch_assoc();

echo json_encode([
    "success" => true,
    "staff" => $staff
]);
