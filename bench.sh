#!/bin/zsh
# ustálený čas snímky vo webovom profile; parametre = časti scény, ktoré sa postupne skryjú
cd ${0:h}; S="b:600,150,g,265,6;d:-20,-30,60,110,-6;n:478,147,g,2,2;l:0,-62,g,0,8;h:-120,-60,g,60,10"
for h in "" "$@"; do printf "%-28s" "bez: $h"; SKRY="$h" timeout 60 godot --path godot --rendering-method gl_compatibility --resolution 1280x720 --disable-vsync -- --bench "$S" --web 2>&1 | grep -E "rror|BENCH"; done
