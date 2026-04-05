<?php
include "config.php";

$password = "admin123"; // The password you want to set
$hashed_password = password_hash($password, PASSWORD_BCRYPT);

$stmt = $conn->prepare("UPDATE users SET password = ? WHERE email = ?");
$stmt->bind_param("ss", $hashed_password, $email);
$email = "admin@learnify.com";

if ($stmt->execute()) {
    echo json_encode([
        "success" => true,
        "message" => "Admin password updated successfully",
        "password_hash" => $hashed_password,
        "test_email" => "admin@learnify.com",
        "test_password" => "admin123"
    ]);
} else {
    echo json_encode([
        "success" => false,
        "message" => "Failed to update password",
        "error" => $stmt->error
    ]);
}
$stmt->close();
$conn->close();
?>
