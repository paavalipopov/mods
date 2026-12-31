#!/bin/bash
# again.sh [TEST.lua]: back to the main menu, then a new world (start.lua) or the latest one (continue.lua). Changed Lua
# files of the mod count from then on. Afterwards "Click to Start" waits for a click
Z="$(cd "$(dirname "$0")/.." && pwd)"; T="$Z/tests"
printf 'LAB.say("to the menu")\ngetCore():exitToMenu()\n' > "$T/tomenu.lua"
n0=$(grep -c "" "$Z/console.txt")
bash "$T/run.sh" "$Z" "$T/tomenu.lua" 4 > /dev/null
for i in $(seq 1 40); do sleep 1; c=$(grep -c "" "$Z/console.txt"); [ "$c" -lt "$n0" ] && n0=0; tail -n +$((n0+1)) "$Z/console.txt" | grep -aq "KHRUSCHLAB: ready" && break; done
sleep 6
n1=$(grep -c "" "$Z/console.txt")
bash "$T/run.sh" "$Z" "$T/${1:-start.lua}" 20
for i in $(seq 1 60); do c=$(grep -c "" "$Z/console.txt"); [ "$c" -lt "$n1" ] && n1=0; tail -n +$((n1+1)) "$Z/console.txt" | grep -aq "game loading took" && break; sleep 1; done
tail -n +$((n1+1)) "$Z/console.txt" | grep -a "ProjectKhrusch: printed\|ProjectKhrusch: made\|game loading took\|Exception" | cut -c1-330
