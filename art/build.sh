#!/usr/bin/env bash
# Rebuild every 3D scene. Needs Blender 5.2, an OptiX GPU and requirements.txt.
set -euo pipefail
cd "$(dirname "$0")/.."
work=${1:-$(mktemp -d)}
mkdir -p "$work"
python3 art/tubes.py "$work/tubes"
python3 art/labels.py "$work/tubes"

scene() { blender -b --factory-startup --python-exit-code 1 -P "art/$1.py" -- --tubes "$work/tubes" "${@:2}"; }

scene hero --out "$work/hero" --samples 64
scene desk --out "$work/desk"
scene desk --out "$work/desk-narrow" --narrow
python3 art/pack.py hero "$work/hero"
python3 art/pack.py desk "$work/desk"
python3 art/pack.py desk-narrow "$work/desk-narrow"

# Making-of picture and the blank project card.
mkdir -p "$work/stages"
scene hero --only 0 --scale 200 --look wire --samples 32 --out "$work/wire"
scene hero --only 0 --scale 200 --look clay --samples 48 --out "$work/clay"
scene hero --only 0 --scale 200 --samples 64 --out "$work/raw"
for stage in wire clay raw; do cp "$work/$stage/000.png" "$work/stages/$stage.png"; done
cp "$work/hero/000.png" "$work/stages/final.png"
python3 art/making.py "$work/stages"
blender -b --factory-startup --python-exit-code 1 -P art/floppy.py -- "$work/floppy.png"
python3 art/grade.py "$work/floppy.png" assets/projects/blank.png
