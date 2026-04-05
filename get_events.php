<?php
include("config.php");

$today = date("Y-m-d");

$stmt = $conn->prepare(
    "SELECT * FROM events_holidays
     WHERE event_date >= ?
     ORDER BY event_date ASC"
);

$stmt->bind_param("s", $today);
$stmt->execute();

$result = $stmt->get_result();

$events = [];
while ($row = $result->fetch_assoc()) {
    $events[] = $row;
}

echo json_encode([
    "success" => true,
    "events" => $events
]);

$stmt->close();
$conn->close();
?>
