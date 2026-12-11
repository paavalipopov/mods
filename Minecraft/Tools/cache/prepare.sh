#!/bin/bash
# Downloads everything the Industrial Recrafted build needs, for Claude's offline cloud workspace.
# Run it in WSL on the PC: bash /mnt/c/Users/paava/mods/Minecraft/Tools/cache/prepare.sh
# - Builds a copy of the mod in $HOME/indrec-cache with a Gradle home of its own.
# - Packs that Gradle home into parts of at most 380 MB in C:\Users\paava\mc-gradle-linux.
# - Rerunning it downloads only what changed, then repacks.
set -euo pipefail
W="$HOME/indrec-cache"; OUT="${1:-/mnt/c/Users/paava/mc-gradle-linux}"
MOD="$(cd "$(dirname "$0")/../../IndustrialRecrafted" && pwd)"
export GRADLE_USER_HOME="$W/gradle-home"

# Use JDK 21, which the build requires
if ! "${JAVA_HOME:-/nonexistent}/bin/java" -version 2>&1 | grep -q 'version "21'; then
    export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
fi
[ -x "$JAVA_HOME/bin/javac" ] || { echo "JDK 21 is missing: sudo apt install -y openjdk-21-jdk-headless"; exit 1; }

# Copy the mod without any build output
mkdir -p "$W"; rm -rf "$W/project"
cp -r "$MOD" "$W/project"
rm -rf "$W/project/build" "$W/project/.gradle" "$W/project/run" "$W/project/src/generated"
sed -i 's/\r$//' "$W/project/gradlew"

# Build and start each run once, so Gradle downloads Minecraft, NeoForge and the libraries
cd "$W/project"
bash ./gradlew --no-daemon build
bash ./gradlew --no-daemon runData || echo "data run failed; its downloads are kept"
bash ./gradlew --no-daemon runGameTestServer || echo "game test run failed; its downloads are kept"

# Pack the Gradle home, leaving out logs and parts the cloud workspace has or rebuilds
mkdir -p "$OUT"; rm -f "$OUT"/gradle-home.tar.gz.part-*
tar -C "$GRADLE_USER_HOME" --exclude=./daemon --exclude=./wrapper --exclude=./native --exclude=./jdks \
    --exclude=./caches/build-cache-1 -czf - . | split -b 380M -d - "$OUT/gradle-home.tar.gz.part-"
ls -lh "$OUT"
