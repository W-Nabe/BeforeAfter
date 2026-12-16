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
$list = ['.' => files('compar')];  // compar直下は、範囲指定で使う長い動画の置き場
foreach (glob('compar/*', GLOB_ONLYDIR) ?: [] as $dir) {
    $list[substr($dir, strlen('compar/'))] = files($dir);
}
echo json_encode((object)$list, JSON_INVALID_UTF8_SUBSTITUTE);
