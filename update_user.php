<?php
include("config.php");

$data = json_decode(file_get_contents("php://input"), true);

if (empty($data['id'])) {
    echo json_encode(["success" => false, "message" => "User ID required"]);
    exit();
}

$stmt = $conn->prepare(
    "UPDATE users SET full_name = ?, email = ?, phone = ? WHERE id = ?"
);

$stmt->bind_param(
    "sssi",
    $data['full_name'],
    $data['email'],
    $data['phone'],
    $data['id']
);

if ($stmt->execute()) {
    echo json_encode(["success" => true, "message" => "User updated"]);
} else {
    echo json_encode(["success" => false, "message" => $stmt->error]);
}

$stmt->close();
$conn->close();
?>
