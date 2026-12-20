#!/bin/bash
# Prepares the Linux test server in Claude's device shell, once per session.
# - Unpacks server.tar from the pzserver-linux folder into $HOME/pzserver (shared with
#   Item Merge's test server).
# - Writes a server profile that loads the Khrusch map and mod.
set -e
S="$HOME/pzserver"; C="$HOME/pzcache"

# Unpack the server unless it is already there
if [ ! -f "$S/jre64/bin/java" ]; then
    mkdir -p "$S"
    tar -xf "$HOME/mnt/pzserver-linux/server.tar" -C "$S"
fi
# The archive is packed on Windows without execute bits
chmod +x "$S/jre64/bin/"* "$S/jre64/lib/jspawnhelper" 2>/dev/null || true

# Write the profile; the server fills in the other settings
mkdir -p "$C/Server"
printf 'Map=ProjectKhrusch\nMods=ProjectKhrusch\nUPnP=false\n' > "$C/Server/khrusch.ini"
