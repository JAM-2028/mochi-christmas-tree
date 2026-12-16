#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
if [ ! -f index.html ]; then
  echo "index.html 不存在，先构建…"
  python3 tools/apply_night.py || exit 1
fi
( sleep 1; open http://localhost:8080/index.html 2>/dev/null || xdg-open http://localhost:8080/index.html 2>/dev/null ) &
python3 -m http.server 8080
