#!/bin/bash
# Prepares the Linux test server in Claude's device shell, once per session.
# - Unpacks server.tar from the pzserver-linux folder into $HOME/pzserver.
# - Copies the installed game's Java, Lua and scripts over it.
# - Writes a server profile that loads the tutorial map and this mod.
set -e
S="$HOME/pzserver"; C="$HOME/pzcache"

# Unpack the server unless it is already there
if [ ! -x "$S/jre64/bin/java" ]; then
    mkdir -p "$S"
    tar -xf "$HOME/mnt/pzserver-linux/server.tar" -C "$S"
fi

# Bring it up to the installed game's version; server.tar is 42.22.2
G="$HOME/mnt/ProjectZomboid"
if ! cmp -s "$G/projectzomboid.jar" "$S/java/projectzomboid.jar"; then
    for folder in lua scripts AnimSets actiongroups tile_definitions; do
        rsync -a --delete "$G/media/$folder/" "$S/media/$folder/"
    done
    cp "$G/stdlib.lua" "$S/"
    cp "$G/stdlib.lua" "$G/projectzomboid.jar" "$S/java/"
fi

# Write the profile; the server fills in the other settings
mkdir -p "$C/Server"
printf 'Map=challengemaps/Tutorial\nMods=ItemMerge\nUPnP=false\n' > "$C/Server/itemmerge.ini"
