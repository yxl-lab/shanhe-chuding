#!/bin/bash
# Create the standalone walk and performance controls from the main Blender export.
set -eo pipefail
source ./env.sh
mkdir -p qa tmp
test -s blender/山河初定.blend || { echo 'Run bash scripts/blender.sh first.' >&2; exit 1; }
"$BLENDER" -t 2 -b --factory-startup --python-exit-code 1 -P scripts/walkstudy.py > qa/hero5.log 2>&1
"$BLENDER" -t 2 -b blender/入朝主角_步态.blend --python-exit-code 1 -P scripts/walkstudy.py -- verify >> qa/hero5.log 2>&1
"$BLENDER" -t 2 -b blender/入朝主角_步态.blend --python-exit-code 1 -P scripts/offsets.py >qa/offsets.log 2>&1
"$BLENDER" -t 2 -b --disable-autoexec blender/入朝主角_表演调整.blend --python-exit-code 1 -P scripts/offsets.py -- verify >>qa/offsets.log 2>&1
"$BLENDER" -t 2 -b blender/入朝主角_表演调整.blend --python-exit-code 1 -P scripts/recapture.py -- 0 625 1056 --baseline >qa/recapture.log 2>&1
