<?php
header("Content-Type: application/json");
include "config.php";

$class_name = $_GET['class_name'] ?? '';

// Treat 'All Classes' (spinner label) as empty (return all students)
$cn_trim = trim(strtolower((string)$class_name));
if ($cn_trim === '' || $cn_trim === 'all classes') {
    $sql = "SELECT id, full_name, class_name FROM users WHERE role='Student' ORDER BY full_name";
    $result = $conn->query($sql);
} else {
    $sql = "SELECT id, full_name, class_name 
            FROM users 
            WHERE role='Student' AND class_name=?
            ORDER BY full_name";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param("s", $class_name);
    $stmt->execute();
    $result = $stmt->get_result();

    // If exact match returned no rows, try a LIKE fallback (helps when naming differs)
    if ($result->num_rows == 0) {
        $like = "%" . $class_name . "%";
        $stmt = $conn->prepare("SELECT id, full_name, class_name FROM users WHERE role='Student' AND class_name LIKE ? ORDER BY full_name");
        $stmt->bind_param("s", $like);
        $stmt->execute();
        $result = $stmt->get_result();
    }
}

$students = [];
while ($row = $result->fetch_assoc()) {
    $students[] = $row;
}

echo json_encode([
    "success" => true,
    "students" => $students
]);
