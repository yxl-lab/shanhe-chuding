#!/bin/bash
set -eo pipefail
source ./env.sh
mkdir -p qa blender
"$BLENDER" -t 2 -b --factory-startup --python-exit-code 1 --python scripts/blend.py -- assets/city > qa/blend.log 2>&1
"$BLENDER" -t 2 -b blender/山河初定.blend --python-exit-code 1 --python scripts/blend.py -- assets/city check > qa/reopen.log 2>&1
tail -5 qa/reopen.log
