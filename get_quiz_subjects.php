<?php
header("Content-Type: application/json");

// Proxy to Django subjects endpoint
$djangoUrl = "http://127.0.0.1:8000/api/quiz/subjects/";

$ch = curl_init($djangoUrl);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 5);
curl_setopt($ch, CURLOPT_TIMEOUT, 10);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);

if ($response === false) {
    echo json_encode(["success" => false, "message" => "Failed to reach Django subjects endpoint", "error" => curl_error($ch)]);
    curl_close($ch);
    exit;
}

if ($httpCode !== 200) {
    echo json_encode(["success" => false, "message" => "Django returned HTTP code " . $httpCode, "raw" => $response]);
    curl_close($ch);
    exit;
}

curl_close($ch);

$decoded = json_decode($response, true);
if ($decoded === null) {
    echo json_encode(["success" => false, "message" => "Invalid JSON from Django", "raw" => $response]);
    exit;
}

// Convert array of subject objects into an array of strings (display names) for the Android client
$subject_strings = [];
if (!empty($decoded['subjects']) && is_array($decoded['subjects'])) {
    foreach ($decoded['subjects'] as $s) {
        if (is_array($s) && isset($s['display'])) {
            $subject_strings[] = $s['display'];
        } elseif (is_string($s)) {
            $subject_strings[] = $s;
        }
    }
}

$out = [
    "success" => $decoded['success'] ?? true,
    "subjects" => $subject_strings,
    "ai_ready" => $decoded['ai_ready'] ?? false
];

echo json_encode($out);
