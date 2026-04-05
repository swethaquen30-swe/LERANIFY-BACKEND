<?php
$host = "localhost";
$user = "learnify";
$password = "learnify@123";
$database = "learnify_db";
$port = 3306;

// DB connect
$conn = new mysqli($host, $user, $password, $database, $port);

// Connection check
if ($conn->connect_error) {
    die("❌ DB Connection failed: " . $conn->connect_error);
}

// Select all users
$sql = "SELECT * FROM users";
$result = $conn->query($sql);

if ($result->num_rows > 0) {

    echo "<h2>Users Table Data</h2>";
    echo "<table border='1' cellpadding='8' cellspacing='0'>";
    echo "<tr>";

    // Column names auto print
    while ($field = $result->fetch_field()) {
        echo "<th>{$field->name}</th>";
    }
    echo "</tr>"; 

    // Row values
    while ($row = $result->fetch_assoc()) {
        echo "<tr>";
        foreach ($row as $value) {
            echo "<td>" . htmlspecialchars($value) . "</td>";
        }
        echo "</tr>";
    }

    echo "</table>";

} else {
    echo "⚠️ No data found in users table";
}

$conn->close();
?>
