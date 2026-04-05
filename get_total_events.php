<?php
header("Content-Type: application/json");
include "config.php";

// Count all events in events_holidays table
$sql = "SELECT COUNT(*) AS cnt FROM events_holidays";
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