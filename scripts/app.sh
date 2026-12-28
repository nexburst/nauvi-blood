#!/bin/bash
# Builds the desktop app: target/nauvi.app, with the command line inside as Resources/nauvi.
# It does not claim `nauvi://`: Blood's windows do not get the system's "open this address" event, and an
# installed nauvi keeps its links. A link given as an argument works.
set -e
cd "$(dirname "$0")/.."
root=$PWD app=$PWD/target/nauvi.app
scripts/blood build win --release -o "$root/target/nauvi-desktop"
scripts/blood build nauvi.main --release -o "$root/target/nauvi"
rm -rf "$app"; mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
cp target/nauvi-desktop "$app/Contents/MacOS/"
cp target/nauvi "$app/Contents/Resources/"
cp -R fonts "$app/Contents/Resources/"
cp packaging/Info.plist "$app/Contents/"
plutil -insert NauviCommit -string "$(git rev-parse --short HEAD)" "$app/Contents/Info.plist"
set=$(mktemp -d)/icon.iconset; mkdir "$set"
for n in 16 32 128 256 512; do
  sips -z $n $n packaging/icon.png --out "$set/icon_${n}x$n.png" >/dev/null
  sips -z $((n * 2)) $((n * 2)) packaging/icon.png --out "$set/icon_${n}x$n@2x.png" >/dev/null
done
iconutil -c icns "$set" -o "$app/Contents/Resources/icon.icns"; rm -r "$(dirname "$set")"
codesign --force --deep -s - "$app"
echo "$app"
