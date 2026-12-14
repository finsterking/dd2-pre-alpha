#!/bin/bash
# Builds the Dear Days 2 Switch code mod. exlaunch's makefiles break on spaces in the path (make recurses forever),
# so the project is copied to a space-free folder, built there, and deploy/ (subsdk9 + main.npdm) copied back.
# usage (from devkitPro's msys2 bash): bash build.sh
set -e
export DEVKITPRO=/opt/devkitpro
SRC="$(cd "$(dirname "$0")/exlaunch" && pwd)"
WORK=/tmp/dd2mod_build
mkdir -p "$WORK"
cp -r "$SRC/Makefile" "$SRC/config.mk" "$SRC/config.json" "$SRC/misc" "$SRC/source" "$WORK/"
cd "$WORK"
make -j8
rm -rf "$SRC/deploy"
cp -r "$WORK/deploy" "$SRC/deploy"
ls -la "$SRC/deploy"
