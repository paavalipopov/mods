#!/bin/bash
# Builds Transport-Lib 1.1.0 with the fix in TransportLib.java, for development runs of Industrial Recrafted.
# Usage: build.sh <output jar>
# - Compiles TransportLib.java offline against Industrial Recrafted's compile classpath.
# - Writes a copy of the original jar with the recompiled class swapped in.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="$(realpath -m "${1:?usage: build.sh <output jar>}")"
cd "$HERE/../../IndustrialRecrafted"

# Get the classpath, which also holds the original Transport-Lib jar
CP="$(gradle --offline -q --init-script "$HERE/fix.gradle" printCompileClasspath | tail -1)"
ORIG="$(tr ':' '\n' <<< "$CP" | grep '/transport-lib-1438695-9620145.jar$')"

# Compile the class and swap it into a copy of the original jar
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
javac --release 21 -g -nowarn -cp "$CP" -d "$W" "$HERE/TransportLib.java"
cp "$ORIG" "$OUT"
(cd "$W" && jar uf "$OUT" com/thepigcat/transportlib/TransportLib*.class)
echo "$OUT"
