<?php
include("config.php");
header("Content-Type: application/json");

$data = json_decode(file_get_contents("php://input"), true);

// Allow class to be optional and validate required fields
if (
    !isset($data['student_id']) ||
    !isset($data['subject']) ||
    !isset($data['total_questions']) ||
    !isset($data['correct_answers']) ||
    !isset($data['score'])
) {
    echo json_encode(["error" => "Invalid input"]);
    exit;
}

$student_id = (int)$data['student_id'];
$subject = $data['subject'];
$class = isset($data['class']) ? $data['class'] : "";
$total_questions = (int)$data['total_questions'];
$correct_answers = (int)$data['correct_answers'];
$score = (int)$data['score'];

$stmt = $conn->prepare(
    "INSERT INTO quiz_attempts 
    (student_id, subject, class, total_questions, correct_answers, score) 
    VALUES (?, ?, ?, ?, ?, ?)"
);

// types: i (student_id), s (subject), s (class), i, i, i
$stmt->bind_param(
    "issiii",
    $student_id,
    $subject,
    $class,
    $total_questions,
    $correct_answers,
    $score
);

$stmt->execute();

$attempt_id = $stmt->insert_id;

echo json_encode([
    "success" => true,
    "attempt_id" => $attempt_id
]);
