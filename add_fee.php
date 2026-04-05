<?php
include("config.php");

$data = json_decode(file_get_contents("php://input"), true);

if (
    empty($data['student_name']) ||
    empty($data['total_amount']) ||
    !isset($data['pending_amount'])
) {
    echo json_encode([
        "success" => false,
        "message" => "Missing required fields"
    ]);
    exit();
}

$student_name = $data['student_name'];
$total_amount = $data['total_amount'];
$pending_amount = $data['pending_amount'];

$status = ($pending_amount == 0) ? "Paid" : "Pending";

$stmt = $conn->prepare(
    "INSERT INTO fees (student_name, total_amount, pending_amount, status)
     VALUES (?, ?, ?, ?)"
);

$stmt->bind_param(
    "sdds",
    $student_name,
    $total_amount,
    $pending_amount,
    $status
);

if ($stmt->execute()) {
    echo json_encode([
        "success" => true,
        "message" => "Fee added successfully"
    ]);
} else {
    echo json_encode([
        "success" => false,
        "message" => $stmt->error
    ]);
}

$stmt->close();
$conn->close();
?>
