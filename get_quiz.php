<?php
header("Content-Type: application/json");

$subject = $_GET['subject'] ?? '';
$class = $_GET['class'] ?? '';
$difficulty = $_GET['difficulty'] ?? '';

if ($subject === '' || $class === '' || $difficulty === '') {
    echo json_encode([
        "error" => "Required params: subject, class, difficulty"
    ]);
    exit;
}

// Python executable
$python = "python";

// Full path to Python script
$script = "C:\\learnify_ai\\quiz_ai.py";

// Escape inputs
$subject = escapeshellarg($subject);
$class = escapeshellarg($class);
$difficulty = escapeshellarg($difficulty);

$command = "$python $script $subject $class $difficulty";

// Execute
$output = shell_exec($command);

// Return result
echo $output;
