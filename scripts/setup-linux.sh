#!/bin/bash
# Installs what building nauvi needs on Debian or Ubuntu (x86-64 or ARM): Clang and lld 19, the libraries of the window, wgpu-native
# and Blood. Uses sudo for apt and /usr/local. Does only what is still missing. On another distribution install the same by hand:
# AGENTS.md has the list.
set -euo pipefail
blood=0.0.26 wgpu=v29.0.1.1
case $(uname -m) in
    x86_64) arch=x86_64 sum=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a ;;
    aarch64) arch=aarch64 sum=015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a ;;
    *) echo "Blood has no build for $(uname -m)" >&2; exit 1 ;;
esac
command -v apt-get >/dev/null || { echo "no apt-get here: install the packages that AGENTS.md lists, then run this for the rest" >&2; exit 1; }
root=(); [ "$(id -u)" = 0 ] || root=(sudo)
apt() { "${root[@]}" env DEBIAN_FRONTEND=noninteractive apt-get "$@"; }

apt update -q
apt install -yq --no-install-recommends ca-certificates curl gnupg unzip git xz-utils pkg-config libwayland-dev libxkbcommon-dev \
    libxcb1-dev libxcb-randr0-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev libdbus-1-dev libvulkan1 mesa-vulkan-drivers xdg-utils
if ! command -v clang-19 >/dev/null; then
    if ! apt install -yq --no-install-recommends clang-19 lld-19; then
        # Older releases have no Clang 19 of their own.
        . /etc/os-release
        curl -fsSL https://apt.llvm.org/llvm-snapshot.gpg.key | "${root[@]}" gpg --batch --yes --dearmor -o /usr/share/keyrings/llvm.gpg
        echo "deb [signed-by=/usr/share/keyrings/llvm.gpg] https://apt.llvm.org/$VERSION_CODENAME/ llvm-toolchain-$VERSION_CODENAME-19 main" |
            "${root[@]}" tee /etc/apt/sources.list.d/llvm-19.list >/dev/null
        apt update -q
        apt install -yq --no-install-recommends clang-19 lld-19
    fi
fi

# Only the static library: it goes into the program, so the program needs no wgpu where it runs.
if [ ! -f /usr/local/lib/libwgpu_native.a ]; then
    d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
    curl -fsSL -o "$d/wgpu.zip" "https://github.com/gfx-rs/wgpu-native/releases/download/$wgpu/wgpu-linux-$arch-release.zip"
    echo "$sum  $d/wgpu.zip" | sha256sum -c -
    unzip -q "$d/wgpu.zip" -d "$d/wgpu"
    "${root[@]}" install -Dm644 -t /usr/local/include/webgpu "$d"/wgpu/include/webgpu/*.h
    "${root[@]}" install -Dm644 -t /usr/local/lib "$d/wgpu/lib/libwgpu_native.a"
fi

if ! "$HOME/.blood/bin/blood" --version 2>/dev/null | grep -q "^blood $blood "; then
    curl -fsSL "https://raw.githubusercontent.com/anomalyco/blood/v$blood/tools/install/install.sh" | sh -s -- --version "$blood"
fi
echo "ready: scripts/blood check"
