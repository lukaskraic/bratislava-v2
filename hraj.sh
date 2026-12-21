#!/bin/sh
# Spustí prechádzku v Godote 4.8. Pri prvom spustení rozbalí interiér a naimportuje dáta (pár minút).
cd "$(dirname "$0")"; G="${GODOT:-godot}"
[ -f godot/models/interior.glb ] || gunzip -k godot/models/interior.glb.gz
[ -d godot/.godot/imported ] || "$G" --headless --path godot --import
exec "$G" --path godot --fullscreen
