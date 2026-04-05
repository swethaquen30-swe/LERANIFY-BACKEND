<?php
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type");

// Handle preflight request (important for Android)
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Read JSON from frontend
$raw = file_get_contents("php://input");
$data = json_decode($raw, true);

if (!$data) {
    echo json_encode([
        "success" => false,
        "message" => "Invalid JSON",
        "raw" => $raw
    ]);
    exit;
}

$quiz_id = $data["quiz_id"] ?? "";
$answers = $data["answers"] ?? [];

if ($quiz_id === "" || empty($answers)) {
    echo json_encode([
        "success" => false,
        "message" => "quiz_id and answers required"
    ]);
    exit;
}

// Django API URL
$djangoUrl = "http://127.0.0.1:8000/api/quiz/submit/";

// Prepare data
$postData = json_encode([
    "quiz_id" => $quiz_id,
    "answers" => $answers
]);

$ch = curl_init($djangoUrl);
curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_POST => true,
    CURLOPT_HTTPHEADER => [
        "Content-Type: application/json"
    ],
    CURLOPT_POSTFIELDS => $postData,
    CURLOPT_TIMEOUT => 30
]);

$response = curl_exec($ch);

// Debug curl error
if ($response === false) {
    echo json_encode([
        "success" => false,
        "message" => "Curl error",
        "error" => curl_error($ch)
    ]);
    curl_close($ch);
    exit;
}

$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

// If Django rejected request
if ($httpCode !== 200) {
    echo json_encode([
        "success" => false,
        "message" => "Django API error",
        "status_code" => $httpCode,
        "response" => $response
    ]);
    exit;
}

// Parse Django response
$djangoRes = json_decode($response, true);
if (!$djangoRes || !isset($djangoRes['success']) || !$djangoRes['success']) {
    echo json_encode([
        "success" => false,
        "message" => "Invalid response from evaluator",
        "raw" => $response
    ]);
    exit;
}

// If student info included, save to local MySQL via existing scripts
$student_id = $data['student_id'] ?? null;
$class = $data['class'] ?? null;
$subject = $data['subject'] ?? null;
$attempt_id = null;

if ($student_id !== null) {
    // Prepare payload for save_quiz_result.php
    $resultPayload = json_encode([
        "student_id" => (int)$student_id,
        "subject" => $subject ?? "",
        "class" => $class ?? "",
        "total_questions" => $djangoRes['total'] ?? 0,
        "correct_answers" => $djangoRes['score'] ?? 0,
        "score" => isset($djangoRes['percentage']) ? (int)round($djangoRes['percentage']) : ($djangoRes['score'] ?? 0)
    ]);

    $ch2 = curl_init("save_quiz_result.php");
    curl_setopt($ch2, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch2, CURLOPT_POST, true);
    curl_setopt($ch2, CURLOPT_HTTPHEADER, ["Content-Type: application/json"]);
    curl_setopt($ch2, CURLOPT_POSTFIELDS, $resultPayload);
    $res2 = curl_exec($ch2);
    if ($res2 !== false) {
        $parsed2 = json_decode($res2, true);
        if ($parsed2 && isset($parsed2['attempt_id'])) {
            $attempt_id = $parsed2['attempt_id'];
        }
    }
    curl_close($ch2);

    // Save answers if we have attempt_id and evaluator returned per-question results
    if ($attempt_id !== null && isset($djangoRes['results']) && is_array($djangoRes['results'])) {
        $answersToSave = [];
        foreach ($djangoRes['results'] as $r) {
            // convert letter to index 1..4 (A->1)
            $map = ["A" => 1, "B" => 2, "C" => 3, "D" => 4];
            $selected = isset($r['user_answer']) ? (strtoupper($r['user_answer']) ?? "") : "";
            $correct = isset($r['correct_answer']) ? (strtoupper($r['correct_answer']) ?? "") : "";
            $answersToSave[] = [
                "attempt_id" => $attempt_id,
                "question" => (string)($r['question_id'] ?? ''),
                "selected_option" => isset($map[$selected]) ? $map[$selected] : 0,
                "correct_option" => isset($map[$correct]) ? $map[$correct] : 0,
                "is_correct" => $r['is_correct'] ? 1 : 0
            ];
        }

        $ch3 = curl_init("save_quiz_answers.php");
        curl_setopt($ch3, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch3, CURLOPT_POST, true);
        curl_setopt($ch3, CURLOPT_HTTPHEADER, ["Content-Type: application/json"]);
        curl_setopt($ch3, CURLOPT_POSTFIELDS, json_encode(["attempt_id" => $attempt_id, "answers" => $answersToSave]));
        curl_exec($ch3);
        curl_close($ch3);
    }
}

// Return Django response + attempt_id if saved
$djangoRes['attempt_id'] = $attempt_id;

echo json_encode($djangoRes);
