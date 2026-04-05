<?php
include "config.php";

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    echo json_encode(["success" => false, "message" => "Invalid request"]);
    exit;
}

$title = $_POST['title'] ?? '';
$subject = $_POST['subject'] ?? '';
$class_name = $_POST['class_name'] ?? '';
$uploaded_by = $_POST['uploaded_by'] ?? '';

if (!$title || !$subject || !$class_name || !$uploaded_by || !isset($_FILES['pdf'])) {
    echo json_encode(["success" => false, "message" => "Missing fields"]);
    exit;
}

$file = $_FILES['pdf'];
$ext = strtolower(pathinfo($file['name'], PATHINFO_EXTENSION));

if ($ext !== 'pdf') {
    echo json_encode(["success" => false, "message" => "Only PDF allowed"]);
    exit;
}

$filename = time() . "_" . basename($file['name']);
$uploadDir = "uploads/study_materials/";
$targetPath = $uploadDir . $filename;

if (!move_uploaded_file($file['tmp_name'], $targetPath)) {
    echo json_encode(["success" => false, "message" => "File upload failed"]);
    exit;
}

$stmt = $conn->prepare("
    INSERT INTO study_materials (title, subject, class_name, file_path, uploaded_by)
    VALUES (?, ?, ?, ?, ?)
");
$stmt->bind_param("ssssi", $title, $subject, $class_name, $targetPath, $uploaded_by);

if ($stmt->execute()) {
    echo json_encode(["success" => true, "message" => "Study material uploaded"]);
} else {
    echo json_encode(["success" => false, "message" => "Database error"]);
}
