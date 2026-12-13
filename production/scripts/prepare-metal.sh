#!/bin/bash
# Run after build-scene.sh on macOS with Metal and a working Apple toolchain.
set -eo pipefail
source ./env.sh
test -s assets/city.geo || { echo 'Run bash scripts/build-scene.sh first.' >&2; exit 1; }
"$PY" scripts/pack.py
"$PY" scripts/dawn.py
bash scripts/compile.sh
bin/ambient
