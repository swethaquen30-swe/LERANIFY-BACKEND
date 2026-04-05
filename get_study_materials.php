<?php
header("Content-Type: application/json");
include "config.php";

$class_name = $_GET['class_name'] ?? '';
$subject = $_GET['subject'] ?? 'All';

// If no class specified, return all materials across classes
if (trim($class_name) === '') {
    if ($subject === "All") {
        $stmt = $conn->prepare(
            "SELECT id, title, subject, 'PDF' AS type, file_path, uploaded_at 
             FROM study_materials
             ORDER BY uploaded_at DESC"
        );
    } else {
        $stmt = $conn->prepare(
            "SELECT id, title, subject, 'PDF' AS type, file_path, uploaded_at
             FROM study_materials
             WHERE subject = ?
             ORDER BY uploaded_at DESC"
        );
        $stmt->bind_param("s", $subject);
    }
} else {
    if ($subject === "All") {
        $stmt = $conn->prepare(
            "SELECT id, title, subject, 'PDF' AS type, file_path, uploaded_at 
             FROM study_materials
             WHERE class_name = ?
             ORDER BY uploaded_at DESC"
        );
        $stmt->bind_param("s", $class_name);
    } else {
        $stmt = $conn->prepare(
            "SELECT id, title, subject, 'PDF' AS type, file_path, uploaded_at
             FROM study_materials
             WHERE class_name = ? AND subject = ?
             ORDER BY uploaded_at DESC"
        );
        $stmt->bind_param("ss", $class_name, $subject);
    }
}

$stmt->execute();
$result = $stmt->get_result();

$materials = [];
while ($row = $result->fetch_assoc()) {
        // Build a download URL based on incoming request host/scheme so clients can reach the file
        $scheme = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
        $host = $_SERVER['HTTP_HOST'] ?? 'localhost';
        $basePath = $scheme . '://' . $host . '/Learnify/';

        $materials[] = [
            "id" => (int)$row['id'],
            "title" => $row['title'],
            "subject" => $row['subject'],
            "type" => $row['type'],
            "downloadUrl" => $basePath . ltrim($row['file_path'], '/'),
            "uploaded_at" => $row['uploaded_at']
        ];
}

echo json_encode([
    "success" => true,
    "materials" => $materials
]);
