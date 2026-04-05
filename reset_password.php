<?php
header("Content-Type: application/json");
include("config.php");

$data = json_decode(file_get_contents("php://input"), true);

$email = $data['email'] ?? '';
$newPassword = $data['new_password'] ?? '';
$confirmPassword = $data['confirm_password'] ?? '';

if (empty($email) || empty($newPassword) || empty($confirmPassword)) {
    echo json_encode([
        "success" => false,
        "message" => "All fields are required"
    ]);
    exit;
}

if ($newPassword !== $confirmPassword) {
    echo json_encode([
        "success" => false,
        "message" => "Passwords do not match"
    ]);
    exit;
}

// Check if email exists
$stmt = $conn->prepare("SELECT id FROM users WHERE email = ?");
$stmt->bind_param("s", $email);
$stmt->execute();
$result = $stmt->get_result();

if ($result->num_rows === 0) {
    echo json_encode([
        "success" => false,
        "message" => "Email not registered"
    ]);
    exit;
}

// Update password
$hashedPassword = password_hash($newPassword, PASSWORD_DEFAULT);

$updateStmt = $conn->prepare(
    "UPDATE users SET password = ? WHERE email = ?"
);
$updateStmt->bind_param("ss", $hashedPassword, $email);

if ($updateStmt->execute()) {
    echo json_encode([
        "success" => true,
        "message" => "Password reset successful"
    ]);
} else {
    echo json_encode([
        "success" => false,
        "message" => "Failed to reset password"
    ]);
}
?>
