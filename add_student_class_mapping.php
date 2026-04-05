<?php
header("Content-Type: application/json");
include 'config.php';
$student_id = isset($_GET['student_id']) ? intval($_GET['student_id']) : 5;
$class_id = isset($_GET['class_id']) ? intval($_GET['class_id']) : 1;

// Check if mapping exists
$chk = $conn->prepare("SELECT 1 FROM student_classes WHERE student_id = ? AND class_id = ? LIMIT 1");
if ($chk) {
    $chk->bind_param('ii', $student_id, $class_id);
    $chk->execute();
    $r = $chk->get_result();
    if ($r && $r->num_rows > 0) {
        echo json_encode(['success' => true, 'message' => 'Mapping already exists', 'student_id' => $student_id, 'class_id' => $class_id]);
        $chk->close();
        $conn->close();
        exit();
    }
    $chk->close();
}

$ins = $conn->prepare("INSERT INTO student_classes (student_id, class_id) VALUES (?, ?)");
if ($ins) {
    $ins->bind_param('ii', $student_id, $class_id);
    if ($ins->execute()) {
        echo json_encode(['success' => true, 'message' => 'Mapping inserted', 'student_id' => $student_id, 'class_id' => $class_id]);
        $ins->close();
        $conn->close();
        exit();
    } else {
        echo json_encode(['success' => false, 'message' => 'Insert failed', 'error' => $conn->error]);
        $ins->close();
        $conn->close();
        exit();
    }
}

echo json_encode(['success' => false, 'message' => 'Could not prepare insert', 'error' => $conn->error]);
$conn->close();
?>