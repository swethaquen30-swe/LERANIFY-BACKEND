<?php
include("config.php");

$student_id = isset($_GET['student_id']) ? intval($_GET['student_id']) : null;

if (!$student_id) {
    echo json_encode([
        "success" => false,
        "message" => "Student ID required"
    ]);
    exit();
}

// First, try to find class via the student_classes link
$stmt = $conn->prepare(
    "SELECT c.id, c.grade, c.section, c.class_teacher, c.total_students
     FROM classes c
     INNER JOIN student_classes sc ON c.id = sc.class_id
     WHERE sc.student_id = ?"
);

if ($stmt) {
    $stmt->bind_param("i", $student_id);
    $stmt->execute();
    $result = $stmt->get_result();

    if ($result && $result->num_rows === 1) {
        $class = $result->fetch_assoc();
        echo json_encode([
            "success" => true,
            "class" => $class
        ]);
        $stmt->close();
        $conn->close();
        exit();
    }
    $stmt->close();
}

// Additional check: if join unexpectedly returned no rows, try direct lookup in student_classes
$chk = $conn->prepare("SELECT class_id FROM student_classes WHERE student_id = ? LIMIT 1");
if ($chk) {
    $chk->bind_param('i', $student_id);
    $chk->execute();
    $resChk = $chk->get_result();
    if ($resChk && $resChk->num_rows === 1) {
        $r = $resChk->fetch_assoc();
        $cid = (int)$r['class_id'];
        $chk->close();
        $stmtC = $conn->prepare("SELECT id, grade, section, class_teacher, total_students FROM classes WHERE id = ? LIMIT 1");
        if ($stmtC) {
            $stmtC->bind_param('i', $cid);
            $stmtC->execute();
            $rc = $stmtC->get_result();
            if ($rc && $rc->num_rows === 1) {
                $class = $rc->fetch_assoc();
                echo json_encode([
                    "success" => true,
                    "class" => $class
                ]);
                $stmtC->close();
                $conn->close();
                exit();
            }
            $stmtC->close();
        }
    }
    $chk->close();
}

// Fallback: try student's class_name from users table (some rows may store class there)
$stmt2 = $conn->prepare("SELECT class_name FROM users WHERE id = ? AND role = 'Student'");
if ($stmt2) {
    $stmt2->bind_param("i", $student_id);
    $stmt2->execute();
    $res2 = $stmt2->get_result();

    if ($res2 && $res2->num_rows === 1) {
        $row = $res2->fetch_assoc();
        $class_name = $row['class_name'];
        $stmt2->close();

        // Find class by class_name (tolerant matching)
        // Normalize the student's class_name by removing non-alphanumeric characters and lowercasing
        $norm = strtolower(preg_replace('/[^a-z0-9]/', '', $class_name));

        // Try matching using SQL LIKE by turning non-alnum characters into wildcards
        $likePattern = '%' . strtolower(preg_replace('/[^a-z0-9]+/i', '%', $class_name)) . '%';

        $stmt3 = $conn->prepare("SELECT id, grade, section, class_teacher, total_students, class_name FROM classes WHERE LOWER(class_name) LIKE ? OR LOWER(CONCAT(grade,' ',section)) LIKE ? LIMIT 1");
        if ($stmt3) {
            $stmt3->bind_param('ss', $likePattern, $likePattern);
            $stmt3->execute();
            $r3 = $stmt3->get_result();
            if ($r3 && $r3->num_rows === 1) {
                $rowc = $r3->fetch_assoc();

                // Create a one-time mapping in student_classes if it doesn't exist yet
                $chk = $conn->prepare("SELECT 1 FROM student_classes WHERE student_id = ? AND class_id = ? LIMIT 1");
                if ($chk) {
                    $chk->bind_param('ii', $student_id, $rowc['id']);
                    $chk->execute();
                    $cres = $chk->get_result();
                    if (! $cres || $cres->num_rows === 0) {
                        $ins = $conn->prepare("INSERT INTO student_classes (student_id, class_id) VALUES (?, ?)");
                        if ($ins) {
                            $ins->bind_param('ii', $student_id, $rowc['id']);
                            $ins->execute();
                            $ins->close();
                        }
                    }
                    $chk->close();
                }

                $class = [
                    'id' => $rowc['id'],
                    'grade' => $rowc['grade'],
                    'section' => $rowc['section'],
                    'class_teacher' => $rowc['class_teacher'],
                    'total_students' => $rowc['total_students']
                ];
                echo json_encode([
                    "success" => true,
                    "class" => $class
                ]);
                $stmt3->close();
                $conn->close();
                exit();
            }
            $stmt3->close();
        }
        if ($stmt3) {
            $stmt3->bind_param('ss', $likePattern, $likePattern);
            $stmt3->execute();
            $r3 = $stmt3->get_result();
            if ($r3 && $r3->num_rows === 1) {
                $rowc = $r3->fetch_assoc();
                $class = [
                    'id' => $rowc['id'],
                    'grade' => $rowc['grade'],
                    'section' => $rowc['section'],
                    'class_teacher' => $rowc['class_teacher'],
                    'total_students' => $rowc['total_students']
                ];
                echo json_encode([
                    "success" => true,
                    "class" => $class
                ]);
                $stmt3->close();
                $conn->close();
                exit();
            }
            $stmt3->close();
        }

        // Fallback to the more expensive normalization scan if LIKE didn't match
        $stmt4 = $conn->prepare("SELECT id, grade, section, class_teacher, total_students, class_name FROM classes");
        if ($stmt4) {
            $stmt4->execute();
            $r4 = $stmt4->get_result();
            while ($rowc = $r4->fetch_assoc()) {
                $cand = isset($rowc['class_name']) ? $rowc['class_name'] : ($rowc['grade'] . ' ' . $rowc['section']);
                $candNorm = strtolower(preg_replace('/[^a-z0-9]/', '', $cand));
                if ($candNorm === $norm || strpos($candNorm, $norm) !== false || strpos($norm, $candNorm) !== false) {
                    // Create a one-time mapping for the student to the inferred class
                    $chk = $conn->prepare("SELECT 1 FROM student_classes WHERE student_id = ? AND class_id = ? LIMIT 1");
                    if ($chk) {
                        $chk->bind_param('ii', $student_id, $rowc['id']);
                        $chk->execute();
                        $cres = $chk->get_result();
                        if (! $cres || $cres->num_rows === 0) {
                            $ins = $conn->prepare("INSERT INTO student_classes (student_id, class_id) VALUES (?, ?)");
                            if ($ins) {
                                $ins->bind_param('ii', $student_id, $rowc['id']);
                                $ins->execute();
                                $ins->close();
                            }
                        }
                        $chk->close();
                    }

                    $class = [
                        'id' => $rowc['id'],
                        'grade' => $rowc['grade'],
                        'section' => $rowc['section'],
                        'class_teacher' => $rowc['class_teacher'],
                        'total_students' => $rowc['total_students']
                    ];
                    echo json_encode([
                        "success" => true,
                        "class" => $class
                    ]);
                    $stmt4->close();
                    $conn->close();
                    exit();
                }
            }
            $stmt4->close();
        }

        echo json_encode([
            "success" => false,
            "message" => "Class not found for student's class_name"
        ]);
        $conn->close();
        exit();
    }
    $stmt2->close();
}

// Nothing found
echo json_encode([
    "success" => false,
    "message" => "Class not found"
]);

$conn->close();
