#!/bin/bash
# menu.sh: waits until the main menu is there (at most 80 s)
Z="$(cd "$(dirname "$0")/.." && pwd)"
for i in $(seq 1 40); do
    if [ $(( $(date +%s) - $(stat -c %Y "$Z/console.txt") )) -lt 90 ] && grep -aq "KHRUSCHLAB: ready" "$Z/console.txt" && grep -aq "binkId" "$Z/console.txt"; then sleep 3; echo "menu"; exit; fi
    sleep 2
done
echo "no menu"
