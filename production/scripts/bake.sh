#!/bin/bash
set -e
source ./env.sh
export OMP_NUM_THREADS=4
"$BLENDER" -b -t 4 --factory-startup --python-exit-code 1 --python scripts/fluid.py -- "$@"
