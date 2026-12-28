#!/bin/bash
# Builds the desktop app: target/nauvi.app, with the command line inside as Resources/nauvi.
# It does not claim `nauvi://`: Blood's windows do not get the system's "open this address" event, and an
# installed nauvi keeps its links. A link given as an argument works.
set -e
cd "$(dirname "$0")/.."
scripts/blood pkg fetch >/dev/null  # Blood's own packages, once
root=$PWD app=$PWD/target/nauvi.app
mkdir -p target/app
scripts/blood build win --release -o "$root/target/app/nauvi-desktop"
scripts/blood build nauvi.main --release -o "$root/target/app/nauvi"
rm -rf "$app"; mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
cp target/app/nauvi-desktop "$app/Contents/MacOS/"
cp target/app/nauvi "$app/Contents/Resources/"
# The same two files, so that each finds the commit it was built from in Info.plist.
ln -sf nauvi.app/Contents/MacOS/nauvi-desktop target/nauvi-desktop
ln -sf nauvi.app/Contents/Resources/nauvi target/nauvi
cp -R fonts "$app/Contents/Resources/"
cp packaging/Info.plist "$app/Contents/"
plutil -insert NauviCommit -string "$(git describe --always --dirty 2>/dev/null || echo unknown)" "$app/Contents/Info.plist"
set=$(mktemp -d)/icon.iconset; mkdir "$set"
for n in 16 32 128 256 512; do
  sips -z $n $n packaging/icon.png --out "$set/icon_${n}x$n.png" >/dev/null
  sips -z $((n * 2)) $((n * 2)) packaging/icon.png --out "$set/icon_${n}x$n@2x.png" >/dev/null
done
iconutil -c icns "$set" -o "$app/Contents/Resources/icon.icns"; rm -r "$(dirname "$set")"
codesign --force --deep -s - "$app"
echo "$app"
