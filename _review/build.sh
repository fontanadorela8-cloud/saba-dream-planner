#!/bin/sh
# Assemble the existing site with review files in a fresh, isolated directory.
set -eu
cd "$(dirname "$0")"
dest=$(mktemp -d)/saba-dream-planner
mkdir "$dest"
cp -R ../assets ../style.css "$dest/"
cp -R assets *.js index.html "$dest/"
echo "$dest"
