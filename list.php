<?php
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
chdir(__DIR__);
$list = [];
foreach (glob('compar/*', GLOB_ONLYDIR) ?: [] as $dir) {
    $files = [];
    foreach (scandir($dir) as $name) {
        $path = "$dir/$name";
        if (is_file($path)) $files[$name] = @filemtime($path) . '-' . @filesize($path);
    }
    $list[substr($dir, strlen('compar/'))] = (object)$files;
}
echo json_encode((object)$list, JSON_INVALID_UTF8_SUBSTITUTE);
