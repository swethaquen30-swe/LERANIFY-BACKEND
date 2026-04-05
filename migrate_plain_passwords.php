<?php
// migrate_plain_passwords.php
// Usage: php migrate_plain_passwords.php [--dry-run]

if (php_sapi_name() !== 'cli') {
    echo "This script must be run from the command line.\n";
    exit(1);
}

require __DIR__ . '/config.php';

$dryRun = in_array('--dry-run', $argv, true);

echo "*** Plain-text password migration script ***\n";
echo "Backup your database before running this script.\n";
if ($dryRun) {
    echo "Running in dry-run mode: no changes will be made.\n";
} else {
    echo "This will replace plain-text passwords with bcrypt hashes.\n";
    echo "Type 'yes' to continue: ";
    $handle = fopen("php://stdin", "r");
    $line = trim(fgets($handle));
    if (strtolower($line) !== 'yes') {
        echo "Aborted by user.\n";
        exit(0);
    }
}

$sql = "SELECT id, email, password FROM users";
$res = $conn->query($sql);
if (!$res) {
    echo "Failed to query users: " . $conn->error . "\n";
    exit(1);
}

$updated = 0;
$checked = 0;

while ($row = $res->fetch_assoc()) {
    $checked++;
    $stored = $row['password'];

    // Skip empty passwords
    if ($stored === '') continue;

    // If already bcrypt-hashed, skip
    if (preg_match('/^\$2[aby]\$/', $stored)) {
        continue;
    }

    $email = $row['email'];

    if ($dryRun) {
        echo "Would hash password for id={$row['id']} email={$email}\n";
        $updated++;
        continue;
    }

    $newHash = password_hash($stored, PASSWORD_BCRYPT);
    $stmt = $conn->prepare("UPDATE users SET password = ? WHERE id = ?");
    $stmt->bind_param("si", $newHash, $row['id']);
    if ($stmt->execute()) {
        echo "Updated id={$row['id']} email={$email}\n";
        $updated++;
    } else {
        echo "Failed to update id={$row['id']} email={$email}: " . $stmt->error . "\n";
    }
    $stmt->close();
}

echo "Checked {$checked} users. Updated {$updated} accounts." . PHP_EOL;
$conn->close();

?>