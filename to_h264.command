#!/bin/bash
# Mac: ダブルクリックで compar 内のH.265動画をH.264に変換します(ffmpegが必要)
cd "$(dirname "$0")" || exit 1
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ] || ! command -v ffmpeg >/dev/null 2>&1; then
  echo "Python 3 と ffmpeg が必要です。"
  echo "Homebrew が入っていれば、ターミナルで  brew install ffmpeg  を実行してください。"
  read -n 1 -s -r -p "何かキーを押すと閉じます"
  exit 1
fi
"$PY" to_h264.py "$@"
echo
read -n 1 -s -r -p "終わりました。何かキーを押すと閉じます"
