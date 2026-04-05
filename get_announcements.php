<?php
include("config.php");

$role = isset($_GET['role']) ? $_GET['role'] : "";

if (!empty($role)) {
    $stmt = $conn->prepare(
        "SELECT * FROM announcements
         WHERE send_to = ? OR send_to = 'Both'
         ORDER BY created_at DESC"
    );
    $stmt->bind_param("s", $role);
} else {
    $stmt = $conn->prepare(
        "SELECT * FROM announcements
         ORDER BY created_at DESC"
    );
}

$stmt->execute();
$result = $stmt->get_result();

$announcements = [];
while ($row = $result->fetch_assoc()) {
    $announcements[] = $row;
}

echo json_encode([
    "success" => true,
    "announcements" => $announcements
]);

$stmt->close();
$conn->close();
?>
