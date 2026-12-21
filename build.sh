#!/bin/sh
# celý build: dáta -> Blender -> import do Godotu (~25 s). ./build.sh [prep] [leaf]
cd "$(dirname "$0")"; P="${PY:-python3}"; case "$*" in *prep*) $P gen/prep.py 2>&1 | grep -E '^hedges|Error'; cp out/splat?.png godot/tex/;; esac
case "$*" in *leaf*) $P gen/leafcard.py;; esac
case "$*" in *prep*|*tprep*) $P gen/town_prep.py | grep -E '^hotovo|Error';; esac
(blender -b --python-exit-code 1 -P gen/town.py 2>&1 | grep -E '^hotovo|Error|line ' | cut -c1-300) &
blender -b --python-exit-code 1 -P gen/build.py 2>&1 | grep -E '^polys|Error|line ' ; wait
timeout 100 godot --headless --path godot --import 2>&1 | grep -iE 'error' | sort | uniq -c | head
