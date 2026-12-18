#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
site=$(sh build.sh)
python -m http.server 18723 -b 127.0.0.1 -d "$(dirname "$site")" >"$site/../server.log" 2>&1 &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
sleep 1
kill -0 "$server"
python tests/all_downloads.py "$1"
