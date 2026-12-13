#!/bin/bash
# Common geometry, animation, cameras, birds and trees. Does not launch Blender.
set -eo pipefail
source ./env.sh
mkdir -p qa previews renders tmp blender deliverables bin
for file in assets/flow/{pool,river}.f16 assets/audio/{mix,ME,DX,music}_v7.wav assets/titles.raw; do
  if [ ! -s "$file" ]; then
    echo "Missing $file. Unzip shanhe-inputs-v8.zip in production/ first." >&2
    exit 1
  fi
done
unset CITY_PREFIX
"$PY" scripts/captions7.py
"$PY" scripts/flight7.py
"$PY" -u scripts/palace.py
"$PY" scripts/crown7.py
