<?php
include("config.php");

// Read JSON input
$data = json_decode(file_get_contents("php://input"), true);

// Trim and validate required fields
$role = isset($data['role']) ? trim($data['role']) : '';
$full_name = isset($data['full_name']) ? trim($data['full_name']) : '';
$email = isset($data['email']) ? trim($data['email']) : '';
$password = isset($data['password']) ? trim($data['password']) : '';

if (empty($role) || empty($full_name) || empty($email) || empty($password)) {
    echo json_encode([
        "success" => false,
        "message" => "Missing required fields"
    ]);
    exit();
}

// Hash password using bcrypt
$hashed_password = password_hash($password, PASSWORD_BCRYPT);

// Optional fields (safe defaults)
$phone           = isset($data['phone']) ? trim($data['phone']) : null;
$gender          = isset($data['gender']) ? trim($data['gender']) : null;
$date_of_joining_raw = isset($data['date_of_joining']) ? trim($data['date_of_joining']) : null;
$date_of_joining = null; // will be converted to YYYY-MM-DD or remain null

// Normalize date formats (accepts d/m/Y, d-m-Y, Y-m-d)
if (!empty($date_of_joining_raw)) {
    $parsed = DateTime::createFromFormat('d/m/Y', $date_of_joining_raw);
    if (!$parsed) $parsed = DateTime::createFromFormat('d-m-Y', $date_of_joining_raw);
    if (!$parsed) $parsed = DateTime::createFromFormat('Y-m-d', $date_of_joining_raw);
    if ($parsed) {
        $date_of_joining = $parsed->format('Y-m-d');
    } else {
        // invalid date, keep null so DB gets NULL and avoid SQL errors
        $date_of_joining = null;
    }
}

$class_name      = '';
$subject         = '';

// Role-based assignment
if ($role === "Student") {

    if (empty($data['class_name'])) {
        echo json_encode([
            "success" => false,
            "message" => "class_name is required for Student"
        ]);
        exit();
    }

    $class_name = trim($data['class_name']);

} else if ($role === "Staff") {

    if (empty($data['subject'])) {
        echo json_encode([
            "success" => false,
            "message" => "subject is required for Staff"
        ]);
        exit();
    }

    $subject = trim($data['subject']);

} else {
    echo json_encode([
        "success" => false,
        "message" => "Invalid role"
    ]);
    exit();
}

// Single prepared statement (BEST PRACTICE)
$stmt = $conn->prepare(
    "INSERT INTO users
    (role, full_name, email, phone, password, gender, date_of_joining, class_name, subject)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
);

if (!$stmt) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Prepare failed: " . $conn->error
    ]);
    $conn->close();
    exit();
}

$stmt->bind_param(
    "sssssssss",
    $role,
    $full_name,
    $email,
    $phone,
    $hashed_password,
    $gender,
    $date_of_joining,
    $class_name,
    $subject
);

// Execute with exception handling to return JSON instead of a fatal error
try {
    if ($stmt->execute()) {
        echo json_encode([
            "success" => true,
            "message" => "User added successfully"
        ]);
    } else {
        http_response_code(500);
        echo json_encode([
            "success" => false,
            "message" => $stmt->error
        ]);
    }
} catch (mysqli_sql_exception $e) {
    // Log the error and a sanitized subset of the payload (do not log the password)
    $sanitized = [
        'role' => $role,
        'full_name' => $full_name,
        'email' => $email,
        'class_name' => isset($data['class_name']) ? $data['class_name'] : null,
        'date_of_joining' => $date_of_joining_raw
    ];
    error_log("add_user.php DB error: " . $e->getMessage() . " payload=" . json_encode($sanitized));

    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Database error: " . $e->getMessage()
    ]);
}

$stmt->close();
$conn->close();