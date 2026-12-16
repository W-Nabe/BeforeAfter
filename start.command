#!/bin/bash
# Mac: ダブルクリックで起動(確認用サーバーを開始してブラウザを開きます)
cd "$(dirname "$0")" || exit 1
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ]; then
  echo "Python 3 が見つかりません。"
  echo "ターミナルで  xcode-select --install  を実行するか、https://www.python.org/ からインストールしてください。"
  read -n 1 -s -r -p "何かキーを押すと閉じます"
  exit 1
fi
"$PY" server.py
status=$?
if [ $status -ne 0 ] && [ $status -ne 130 ]; then
  echo
  echo "起動できませんでした。Python 3 が未インストールの場合は、表示された案内に従ってインストールしてから、もう一度開いてください。"
  read -n 1 -s -r -p "何かキーを押すと閉じます"
fi
