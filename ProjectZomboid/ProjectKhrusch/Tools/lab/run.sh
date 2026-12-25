#!/bin/bash
# run.sh ZOMBOID TEST.lua [seconds]: runs a test in the game (KhruschLab.lua says how) and shows what the game says from
# then on, until the test is over or for so many seconds. ZOMBOID: the game's folder for saves and mods, such as
# ~/mnt/Zomboid
Z="$1"; ID="$(basename "$2" .lua)-$(date +%H%M%S)"
{ echo "$ID"; cat "$2"; } > /tmp/khrusch_lab.txt && cat /tmp/khrusch_lab.txt > "$Z/Lua/khrusch_lab.txt"
said() {
    awk -v id="$ID begins" 'index($0, id) { on = 1 }
        on && /KHRUSCHLAB|ProjectKhrusch:|IngameState.updateInternal/' "$Z/console.txt"
}
for _ in $(seq "${3:-60}"); do
    sleep 1
    said | grep -a -q "KHRUSCHLAB: \(over\>\|.*failed\|.*does not compile\)" && break
done
said | sed 's/^LOG  : [A-Za-z]* *f:[0-9]*> *\(\[ProjectKhrusch\] *\)*//' | cut -c1-600
