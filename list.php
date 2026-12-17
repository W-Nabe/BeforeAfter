<?php
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
chdir(__DIR__);
function files($dir) {
    $files = [];
    foreach (is_dir($dir) ? scandir($dir) : [] as $name) {
        $path = "$dir/$name";
        if (is_file($path)) $files[$name] = @filemtime($path) . '-' . @filesize($path);
    }
    return (object)$files;
}
function fail($code, $error) {
    http_response_code($code);
    echo json_encode(['error' => $error]);
    exit;
}

// ?num=20261211 のとき compar20261211 を使い、指定が無ければ compar を使う
// (数字だけを許可。../ などでほかの場所を覗かれないようにするため)
$num = $_GET['num'] ?? '';
if (!is_string($num) || ($num !== '' && !ctype_digit($num))) fail(400, 'bad_num');
$base = 'compar' . $num;
if ($num !== '' && !is_dir($base)) fail(404, 'not_found');

$list = ['.' => files($base)];  // 直下は、範囲指定で使う長い動画の置き場
foreach (glob("$base/*", GLOB_ONLYDIR) ?: [] as $dir) {
    $list[substr($dir, strlen($base) + 1)] = files($dir);
}
echo json_encode((object)$list, JSON_INVALID_UTF8_SUBSTITUTE);
