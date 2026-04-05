<?php
include("config.php");
header("Content-Type: application/json");

$data = json_decode(file_get_contents("php://input"), true);

if (!isset($data['attempt_id']) || !isset($data['answers'])) {
    echo json_encode(["error" => "Invalid input"]);
    exit;
}

$stmt = $conn->prepare(
    "INSERT INTO quiz_answers 
    (attempt_id, question, selected_option, correct_option, is_correct) 
    VALUES (?, ?, ?, ?, ?)"
);

foreach ($data['answers'] as $ans) {
    $stmt->bind_param(
        "isiii",
        $data['attempt_id'],
        $ans['question'],
        $ans['selected_option'],
        $ans['correct_option'],
        $ans['is_correct']
    );
    $stmt->execute();
}

echo json_encode(["success" => true]);

