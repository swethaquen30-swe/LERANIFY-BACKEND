<?php
header("Content-Type: application/json");
include "config.php";

$sql = "SELECT 
            SUM(CASE WHEN LOWER(status) IN ('p','present') THEN 1 ELSE 0 END) AS present,
            SUM(CASE WHEN LOWER(status) IN ('a','absent') THEN 1 ELSE 0 END) AS absent
        FROM attendance";

$result = $conn->query($sql);
$present = 0;
$absent = 0;
if ($result) {
    $row = $result->fetch_assoc();
    $present = (int)($row['present'] ?? 0);
    $absent = (int)($row['absent'] ?? 0);
}

$total = $present + $absent;
$percent = 0;
if ($total > 0) {
    $percent = round(($present / $total) * 100, 1);
}

echo json_encode([
    "success" => true,
    "present" => $present,
    "absent" => $absent,
    "total" => $total,
    "percent" => $percent
]);

$conn->close();
?>