<?php
header("Content-Type: application/json");
echo json_encode([
    "status" => "OK",
    "message" => "Server is running",
    "time" => date("Y-m-d H:i:s")
]);
