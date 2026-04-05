<?php
include("config.php");
header("Content-Type: application/json");

$student_id = isset($_GET['student_id']) ? (int)$_GET['student_id'] : 0;
$include_answers = isset($_GET['include_answers']) ? (bool)$_GET['include_answers'] : false;

if ($student_id <= 0) {
    echo json_encode(["success" => false, "message" => "student_id required"]);
    exit;
}

$stmt = $conn->prepare("SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY id DESC LIMIT 1");
$stmt->bind_param("i", $student_id);
$stmt->execute();
$res = $stmt->get_result();
$attempt = $res->fetch_assoc();

if (!$attempt) {
    echo json_encode(["success" => false, "message" => "No attempts found"]);
    exit;
}

$response = [
    "success" => true,
    "attempt" => [
        "attempt_id" => (int)$attempt['id'],
        "student_id" => (int)$attempt['student_id'],
        "subject" => $attempt['subject'],
        "class" => $attempt['class'],
        "total_questions" => (int)$attempt['total_questions'],
        "correct_answers" => (int)$attempt['correct_answers'],
        "score" => (int)$attempt['score'],
        "created_at" => $attempt['created_at'] ?? null
    ]
];

if ($include_answers) {
    $aid = (int)$attempt['id'];
    $stmt2 = $conn->prepare("SELECT question, selected_option, correct_option, is_correct FROM quiz_answers WHERE attempt_id = ?");
    $stmt2->bind_param("i", $aid);
    $stmt2->execute();
    $res2 = $stmt2->get_result();
    $answers = [];
    while ($row = $res2->fetch_assoc()) {
        $answers[] = [
            "question" => $row['question'],
            "selected_option" => (int)$row['selected_option'],
            "correct_option" => (int)$row['correct_option'],
            "is_correct" => (int)$row['is_correct']
        ];
    }
    $response['answers'] = $answers;
}

echo json_encode($response);
