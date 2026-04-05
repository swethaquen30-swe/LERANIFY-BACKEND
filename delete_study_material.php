<?php
header("Content-Type: application/json");
include "config.php";

// Accept POST with material id
$data = $_POST;
$material_id = isset($data['material_id']) ? intval($data['material_id']) : 0;

if ($material_id <= 0) {
    echo json_encode(["success" => false, "message" => "Invalid material id"]);
    exit;
}

// Fetch file path to delete file
$stmt = $conn->prepare("SELECT file_path FROM study_materials WHERE id = ?");
$stmt->bind_param("i", $material_id);
$stmt->execute();
$result = $stmt->get_result();
if ($result->num_rows === 0) {
    echo json_encode(["success" => false, "message" => "Material not found"]);
    exit;
}
$row = $result->fetch_assoc();
$file_path = $row['file_path'];
$stmt->close();

// Delete DB record
$del = $conn->prepare("DELETE FROM study_materials WHERE id = ?");
$del->bind_param("i", $material_id);
$ok = $del->execute();
$del->close();

$removedFile = false;
if ($ok) {
    // Try to remove the file from disk (best-effort)
    if (!empty($file_path) && file_exists($file_path)) {
        $removedFile = @unlink($file_path);
    }
    echo json_encode(["success" => true, "message" => "Material deleted", "file_removed" => $removedFile]);
} else {
    echo json_encode(["success" => false, "message" => "Failed to delete material"]);
}

$conn->close();