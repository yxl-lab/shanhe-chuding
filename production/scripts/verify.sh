#!/bin/bash
# Compare both branches of each rendered reel, then check the muxed master.
set -eo pipefail
source ./env.sh
mkdir -p qa tmp previews/dialogue
"$PY" scripts/masterqa.py
"$PY" scripts/pts.py
for i in {1..8}; do
  test -s "renders/3840/part$i.mp4"
  test -s "renders/3840/part$i.hard.mp4"
  "$PY" scripts/subcheck5.py "$i"
done
"$PY" scripts/finalcc8.py
