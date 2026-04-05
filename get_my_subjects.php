<?php
header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");

include("config.php");
ini_set('display_errors', 1);
ini_set('display_startup_errors', 1);
error_reporting(E_ALL);

// Accept class_id as integer OR class_name as fallback
$class_id = isset($_GET['class_id']) ? intval($_GET['class_id']) : null;
$class_name = isset($_GET['class_name']) ? trim($_GET['class_name']) : null;

if (!$class_id && !$class_name) {
    echo json_encode([
        "success" => false,
        "message" => "Class ID or Class Name required"
    ]);
    exit();
}

if ($class_id) {
    // Look up the class_name from classes table using provided class_id
    $stmt = $conn->prepare("SELECT class_name FROM classes WHERE id = ?");
    if ($stmt === false) {
        echo json_encode(["success" => false, "message" => "Failed to prepare class lookup", "error" => $conn->error]);
        exit();
    }

    $stmt->bind_param("i", $class_id);
    $stmt->execute();
    $res = $stmt->get_result();
    if ($res->num_rows !== 1) {
        echo json_encode(["success" => false, "message" => "Class not found"]);
        $stmt->close();
        $conn->close();
        exit();
    }

    $row = $res->fetch_assoc();
    $class_name = $row['class_name'];
    $stmt->close();
}
// else $class_name from query param will be used directly (already set)

// Determine available columns in subjects table so we can safely return optional fields
$colsRes = $conn->query("SHOW COLUMNS FROM subjects");
$availableCols = [];
if ($colsRes) {
    while ($c = $colsRes->fetch_assoc()) {
        $availableCols[] = $c['Field'];
    }
    $colsRes->free();
}

// Desired fields and sensible defaults if the column does not exist
$desired = [
    'subject_name' => "subject_name",
    'teacher_name' => "teacher_name",
    'schedule' => "schedule",
    'created_at' => "created_at",
    'progress' => "progress"
];

$selectParts = [];
foreach ($desired as $key => $col) {
    if (in_array($col, $availableCols)) {
        $selectParts[] = $col;
    } else {
        // Use literal defaults so the query never fails if a column is missing
        if ($key === 'progress') $selectParts[] = "0 AS progress";
        else $selectParts[] = "'' AS $key";
    }
}

$select = implode(", ", $selectParts);

// Fetch subjects for the resolved class_name
$subjects = [];
// If user provided class_name parameter, try exact match first, then tolerant matching using classes table
if (isset($_GET['class_name'])) {

    // Try exact match first
    $stmt = $conn->prepare("SELECT $select FROM subjects WHERE class_name = ?");
    if ($stmt === false) {
        error_log("get_my_subjects: prepare failed exact - " . $conn->error);
        echo json_encode(["success" => false, "message" => "Failed to prepare subjects lookup", "error" => $conn->error]);
        exit();
    }
    $stmt->bind_param("s", $class_name);
    $stmt->execute();
    $result = $stmt->get_result();
    // exact match attempted; proceed if rows returned    if ($result && $result->num_rows > 0) {
        while ($r = $result->fetch_assoc()) { $subjects[] = $r; }
        if ($stmt !== null) { try { $stmt->close(); } catch (Throwable $e) { error_log('get_my_subjects: stmt close error: '. $e->getMessage()); } $stmt = null; }
    } else {
        if ($stmt !== null) { try { $stmt->close(); } catch (Throwable $e) { error_log('get_my_subjects: stmt close error: '. $e->getMessage()); } $stmt = null; }
        // Try to resolve a canonical class_name from classes table using tolerant LIKE
        $likePattern = '%' . preg_replace('/[^a-z0-9]+/i', '%', $class_name) . '%';
        $cstmt = $conn->prepare("SELECT class_name FROM classes WHERE LOWER(class_name) LIKE LOWER(?) OR LOWER(CONCAT(grade,' ',section)) LIKE LOWER(?) LIMIT 1");
        if ($cstmt) {
            $cstmt->bind_param('ss', $likePattern, $likePattern);
            $cstmt->execute();
            $cr = $cstmt->get_result();
            if ($cr && $cr->num_rows > 0) {
                $rowC = $cr->fetch_assoc();
                $canonical = $rowC['class_name'];
                error_log("get_my_subjects: canonical = " . $canonical);
                if ($cstmt !== null) { try { $cstmt->close(); } catch (Throwable $e) { error_log('get_my_subjects: cstmt close error: '. $e->getMessage()); } $cstmt = null; }

                // Fetch subjects for the canonical class name
                $s = $conn->prepare("SELECT $select FROM subjects WHERE class_name = ?");
                if ($s) {
                    $s->bind_param('s', $canonical);
                    $s->execute();
                    $rr = $s->get_result();
                    while ($r2 = $rr->fetch_assoc()) { $subjects[] = $r2; }
                    if ($s !== null) { try { $s->close(); } catch (Throwable $e) { error_log('get_my_subjects: s close error: '. $e->getMessage()); } $s = null; }
                } else {
                    error_log("get_my_subjects: prepare failed canonical select - " . $conn->error);
                }
            } else {
                if ($cstmt !== null) { try { $cstmt->close(); } catch (Throwable $e) { error_log('get_my_subjects: cstmt close error (no rows): '. $e->getMessage()); } $cstmt = null; }
            }
        } else {
            error_log("get_my_subjects: prepare failed classes lookup - " . $conn->error);
        }
    }
} else {
    // use class_id-resolved class_name
    $sql = "SELECT $select FROM subjects WHERE class_name = ?";
    $stmt = $conn->prepare($sql);
    if ($stmt === false) {
        echo json_encode(["success" => false, "message" => "Failed to prepare subjects lookup", "error" => $conn->error]);
        exit();
    }

    $stmt->bind_param("s", $class_name);
    $stmt->execute();
    $result = $stmt->get_result();
    while ($r = $result->fetch_assoc()) { $subjects[] = $r; }
    if ($stmt !== null) { try { $stmt->close(); } catch (Throwable $e) { error_log('get_my_subjects: stmt close error (id branch): '. $e->getMessage()); } $stmt = null; }
}

// At this point $subjects array has been collected from one of the branches above
$subject_names = array_map(function($s){ return $s['subject_name']; }, $subjects);

echo json_encode([
    "success" => true,
    "class_name" => $class_name,
    "subjects" => $subjects,
    "subject_names" => $subject_names
]);

$conn->close();
?>
