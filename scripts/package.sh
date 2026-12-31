#!/bin/bash
# Builds what install.sh installs, for the system and the processor this runs on:
#   target/dist/nauvi-blood-v0.5.1-SYSTEM-PROCESSOR.tar.gz   and its line in target/dist/SHA256SUMS
# Windows has scripts/package.ps1. A Linux package runs where the C library is as new as the one here, or newer: build a package for
# others on Ubuntu 22.04.
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(sed -n 's/^pub const VERSION: str = "\(.*\)"/\1/p' desk/instance.blood) root=$PWD
for f in cli/main.blood mcpd/protocol.blood tags/https.blood win/package.blood packaging/Info.plist; do
    grep -qE "(VERSION: str = |version: )\"$version\"|<string>$version</string>" $f || { echo "$f has another version than desk/instance.blood ($version)" >&2; exit 1; }
done
case $(uname -m) in
    arm64 | aarch64) arch=arm64 ;;
    # For every 64-bit processor, not only those with AVX2.
    *) arch=x86_64; export BLOOD_CPU=${BLOOD_CPU:-x86-64} ;;
esac
if [ "$(uname)" = Darwin ]; then
    name=nauvi-blood-v$version-macos-$arch dir=target/dist/$name
    rm -rf "$dir"; mkdir -p "$dir"
    scripts/app.sh
    cp -R target/nauvi.app "$dir/nauvi-blood.app"
else
    name=nauvi-blood-v$version-linux-$arch dir=target/dist/$name
    rm -rf "$dir"; mkdir -p "$dir"
    scripts/blood pkg fetch >/dev/null
    scripts/blood build win --release -o "$root/$dir/nauvi-desktop"
    scripts/blood build cli --release -o "$root/$dir/nauvi"
    cp -R fonts packaging/icon.png LICENSE "$dir/"
    (git describe --always --dirty 2>/dev/null || echo unknown) > "$dir/commit"
fi
cd target/dist
COPYFILE_DISABLE=1 tar -czf "$name.tar.gz" "$name"
touch SHA256SUMS
{ grep -v "  $name.tar.gz\$" SHA256SUMS || true; if command -v sha256sum >/dev/null; then sha256sum "$name.tar.gz"; else shasum -a 256 "$name.tar.gz"; fi; } > SHA256SUMS.new
mv SHA256SUMS.new SHA256SUMS
echo "$root/target/dist/$name.tar.gz"
