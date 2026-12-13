#!/bin/bash
set -e
mkdir -p bin
clang++ -std=c++17 -O3 -fobjc-arc -framework Foundation -framework Metal scripts/lens.mm -o bin/lens
clang++ -std=c++17 -O3 -fobjc-arc -framework Foundation -framework Metal scripts/ambient.mm -o bin/ambient
