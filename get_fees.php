<?php
include("config.php");

$status = isset($_GET['status']) ? $_GET['status'] : "";

if (!empty($status)) {
    $stmt = $conn->prepare(
        "SELECT * FROM fees WHERE status = ? ORDER BY created_at DESC"
    );
    $stmt->bind_param("s", $status);
} else {
    $stmt = $conn->prepare(
        "SELECT * FROM fees ORDER BY created_at DESC"
    );
}

$stmt->execute();
$result = $stmt->get_result();

$fees = [];
while ($row = $result->fetch_assoc()) {
    $fees[] = $row;
}

echo json_encode([
    "success" => true,
    "fees" => $fees
]);

$stmt->close();
$conn->close();
?>
