#!/bin/bash
# Starts the test server on the Khrusch map, waits until it is up, then asks it to quit.
# Usage: start.sh <log name> [max seconds to wait for startup]
# - Copies the mod (with its built map) from this repo first, or from $MOD if set; run
#   build_map.py before. Adds the Lua file $TEST_LUA to that copy, if set (see check_rooms.py).
# - Writes the server output to $HOME/pzrun/<log name>.log.
S="$HOME/pzserver"; C="$HOME/pzcache"; R="$HOME/pzrun"
MOD="${MOD:-$(cd "$(dirname "$0")/../../ProjectKhrusch" && pwd)}"
L="$R/$1.log"; MAX="${2:-240}"

if [ ! -f "$MOD/common/media/maps/ProjectKhrusch/map.info" ]; then
    echo "no built map in $MOD; run Tools/build_map.py first"; exit 1
fi

# Copy the mod into the server's mods folder
mkdir -p "$R" "$C/mods"
rsync -a --delete "$MOD/" "$C/mods/ProjectKhrusch/"
if [ -n "$TEST_LUA" ]; then cp "$TEST_LUA" "$C/mods/ProjectKhrusch/42.0/media/lua/server/"; fi

# Start the server with a pipe for console commands
cd "$S"
export LD_LIBRARY_PATH="$S/linux64:$S:$S/jre64/lib"
rm -f "$R/in"; mkfifo "$R/in"
env -u JAVA_TOOL_OPTIONS "$S/jre64/bin/java" -Djava.awt.headless=true -Xms256m -Xmx2400m -Dzomboid.steam=0 -Dzomboid.znetlog=1 \
    -Djava.library.path=linux64/ -Djava.security.egd=file:/dev/urandom -XX:-OmitStackTraceInFastThrow \
    -cp java/:java/projectzomboid.jar zombie.network.GameServer \
    -cachedir="$C" -servername khrusch -adminpassword test1234 -nosteam < "$R/in" > "$L" 2>&1 &
PID=$!
exec 3>"$R/in"

# Wait for startup, or dump threads when it takes too long
T0=$(date +%s)
while kill -0 $PID 2>/dev/null; do
    sleep 2
    if grep -q 'SERVER STARTED' "$L"; then echo "started after $(( $(date +%s) - T0 ))s"; break; fi
    if [ $(( $(date +%s) - T0 )) -ge "$MAX" ]; then echo "not started after ${MAX}s, thread dump in log"; kill -3 $PID; sleep 2; break; fi
done
kill -0 $PID 2>/dev/null || echo "server process ended on its own"

# Ask the server to save and quit, then force it if needed
echo quit >&3
for i in $(seq 1 20); do kill -0 $PID 2>/dev/null || break; sleep 1; done
kill -0 $PID 2>/dev/null && { kill $PID; sleep 3; kill -9 $PID 2>/dev/null; echo "had to kill it"; }
exec 3>&-
