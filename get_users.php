<?php
header("Content-Type: application/json");
include("config.php");

// Optional filter by role (Student/Staff/Admin) - case-insensitive
$data = json_decode(file_get_contents("php://input"), true);
$role = isset($data['role']) ? $data['role'] : '';

if (!empty($role)) {
    $stmt = $conn->prepare("SELECT id, role, full_name, email, phone, gender, date_of_joining, class_name, subject FROM users WHERE LOWER(role) = LOWER(?) ORDER BY id DESC");
    $stmt->bind_param("s", $role);
} else {
    $stmt = $conn->prepare("SELECT id, role, full_name, email, phone, gender, date_of_joining, class_name, subject FROM users ORDER BY id DESC");
}

$stmt->execute();
$result = $stmt->get_result();
$users = array();
while ($row = $result->fetch_assoc()) {
    $users[] = $row;
}

echo json_encode([
    "success" => true,
    "users" => $users
]);

$stmt->close();
$conn->close();
?>
