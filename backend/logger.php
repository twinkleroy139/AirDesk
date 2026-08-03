<?php
// PHP Session & Event Logger Middleware
header('Content-Type: application/json');

$logFile = __DIR__ . '/logs.txt';
$data = json_decode(file_get_contents('php://input'), true);

if ($data) {
    $timestamp = date('Y-m-d H:i:s');
    $action = $data['action'] ?? 'UNKNOWN_ACTION';
    $user = $data['user'] ?? 'ANONYMOUS';
    $ip = $_SERVER['REMOTE_ADDR'];

    $logEntry = "[$timestamp] IP: $ip | User: $user | Action: $action" . PHP_EOL;
    file_put_contents($logFile, $logEntry, FILE_APPEND);

    echo json_encode(["status" => "logged", "timestamp" => $timestamp]);
} else {
    echo json_encode(["status" => "error", "message" => "Invalid payload"]);
}
?>