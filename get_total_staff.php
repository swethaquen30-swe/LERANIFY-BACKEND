<?php
header("Content-Type: application/json");
include "config.php";

// Count staff-like roles in users table (Staff / Teacher)
$sql = "SELECT COUNT(*) AS cnt FROM users WHERE LOWER(role) IN ('staff','teacher')";
$result = $conn->query($sql);
$count = 0;
if ($result) {
    $row = $result->fetch_assoc();
    $count = (int)($row['cnt'] ?? 0);
}

echo json_encode([
    "success" => true,
    "count" => $count
]);

$conn->close();
?>