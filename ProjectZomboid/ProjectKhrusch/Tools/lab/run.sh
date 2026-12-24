#!/bin/bash
# run.sh ZOMBOID TEST.lua [seconds]: runs a test in the game (KhruschLab.lua says how) and shows what the game says from
# then on, until the test is over or for so many seconds. ZOMBOID: the game's folder for saves and mods, such as
# ~/mnt/Zomboid
Z="$1"; C="$Z/console.txt"; ID="$(basename "$2" .lua)-$(date +%H%M%S)"
ends() { grep -a -c "KHRUSCHLAB: .*\(over\|failed\|does not compile\)" "$C"; }     # the game sometimes empties the file
BEFORE="$(ends)"
{ echo "$ID"; cat "$2"; } > /tmp/khrusch_lab.txt && cat /tmp/khrusch_lab.txt > "$Z/Lua/khrusch_lab.txt"
for _ in $(seq "${3:-60}"); do
    sleep 1
    [ "$(ends)" != "$BEFORE" ] && break
done
# Everything after the last line that some earlier test ended with
awk -v id="$ID" '/KHRUSCHLAB|ProjectKhrusch:|IngameState.updateInternal/ {
        if (!seen && /KHRUSCHLAB: over/) held = text "\n" $0 "\n"
        if (index($0, id)) seen = 1
        text = text $0 "\n" } END { printf "%s", substr(text, length(held)) }' "$C" |
    sed 's/^LOG  : [A-Za-z]* *f:[0-9]*> *\(\[ProjectKhrusch\] *\)*//' | cut -c1-600
