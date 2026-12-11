#!/bin/bash
# Unpacks the Gradle home made by prepare.sh, so the build runs offline in Claude's cloud workspace.
# Usage: unpack.sh <folder with gradle-home.tar.gz.part-*>
# - Unpacks into ~/.gradle, which Gradle 8.14.3 in /opt/gradle uses.
# - Build afterwards with gradle --offline, since the workspace can't reach the download sites.
set -euo pipefail
SRC="${1:?usage: unpack.sh <folder with the parts>}"

# Join the parts and unpack them
mkdir -p "$HOME/.gradle"
cat "$SRC"/gradle-home.tar.gz.part-* | tar -xzf - -C "$HOME/.gradle"
du -sh "$HOME/.gradle"
