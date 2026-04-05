<?php
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: POST");
header("Access-Control-Allow-Headers: Content-Type");

// Read JSON from Android
$data = json_decode(file_get_contents("php://input"), true);

$subject = $data["subject"] ?? "";
$difficulty = $data["difficulty"] ?? "";

if ($subject == "" || $difficulty == "") {
    echo json_encode([
        "success" => false,
        "message" => "Subject and difficulty required"
    ]);
    exit;
}

// Django API URL (use loopback so XAMPP can reach local Django)
$djangoUrl = "http://127.0.0.1:8000/api/quiz/start/";

// Data to send to Django
$postData = json_encode([
    "subject" => $subject,
    "difficulty" => $difficulty
]);

$ch = curl_init($djangoUrl);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_POST, true);
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    "Content-Type: application/json"
]);
curl_setopt($ch, CURLOPT_POSTFIELDS, $postData);
curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 5);
curl_setopt($ch, CURLOPT_TIMEOUT, 10);

// Execute request
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);

// Debugging info when request fails
if ($response === false) {
    $err = curl_error($ch);
    curl_close($ch);
    echo json_encode([
        "success" => false,
        "message" => "Failed to connect to Django API",
        "curl_error" => $err
    ]);
    exit;
}

if ($httpCode !== 200) {
    curl_close($ch);
    echo json_encode([
        "success" => false,
        "message" => "Django returned HTTP code " . $httpCode,
        "raw" => $response
    ]);
    exit;
}

curl_close($ch);

// Return Django response directly to Android
echo $response;
