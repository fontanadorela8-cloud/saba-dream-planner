#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
site=$(sh build.sh)
dir=$(dirname "$site")
python -m http.server 18721 --bind 127.0.0.1 -d "$dir" >"$dir/server.log" 2>&1 &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
sleep 1
kill -0 "$server"
for test in templates smoke; do
 sed 's/localhost:8091/127.0.0.1:18721/g;s/210,360,800,580/120,180,800,340/' "../tests/$test.py" > "$dir/$test.py"
 python "$dir/$test.py"
done
out=${1:-$dir/results}
if [ "$#" -gt 0 ]; then shift; fi
python portable.py "$site" "$site/planner.html" "$@"
mkdir -p "$out"
cp "$site/planner.html" "$out"/
python tests/job_queue.py
python tests/import.py
python tests/downloads.py
python tests/proof.py "$out"
