#!/bin/sh
set -eu
cd "$(dirname "$0")"
dest=$(mktemp -d)/saba-dream-planner
mkdir -p "$dest/assets/demo"
cp ../style.css *.js index.html "$dest/"
cp ../assets/demo/characters.webp "$dest/assets/demo/"
for name in original preview thumb fonts brand; do
 if [ -d "assets/$name" ]; then cp -R "assets/$name" "$dest/assets/"; fi
done
echo "$dest"
