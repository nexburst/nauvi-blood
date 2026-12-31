#!/bin/sh
# Installs nauvi in Blood for this user on macOS or Linux; no sudo. Windows has install.ps1.
#
#   curl -fsSL https://raw.githubusercontent.com/nexburst/nauvi-blood/main/install.sh | sh      the newest release
#   ./install.sh                     the same, from a copy of this file
#   ./install.sh --build             built here first (scripts/setup-linux.sh installs what that needs on Linux)
#   ./install.sh --package FILE      a package that scripts/package.sh made
#   ./install.sh --cli               with any of these: only the command line
#   ./install.sh --uninstall         takes away what this put there; your settings stay
#
# Linux: ~/.local/share/nauvi-blood, a menu entry that opens nauvi:// links, and the commands nauvi-blood and nauvi-blood-desktop in
# ~/.local/bin. macOS: nauvi-blood.app in /Applications (or ~/Applications), and the command nauvi-blood.
# Nothing of an installed original nauvi is touched: every name here ends in -blood.
#
# Environment: NAUVI_VERSION=v0.5.1 (a release), NAUVI_INSTALL_DIR (the commands), NAUVI_APP_DIR (macOS: the app).
# It is one function called on the last line, so a file cut short runs nothing.

install_nauvi() {
    set -eu
    releases=https://github.com/nexburst/nauvi-blood/releases
    die() { echo "install.sh: $*" >&2; exit 1; }
    cli=0 how=release package=
    while [ $# -gt 0 ]; do
        case $1 in
        --cli) cli=1 ;;
        --build) how=build ;;
        --package) [ $# -gt 1 ] || die "--package needs a file"; how=package package=$2; shift ;;
        --uninstall) how=uninstall ;;
        -h | --help) sed -n '2,16s/^# \{0,1\}//p' "$0"; return 0 ;;
        *) die "unknown option $1 (try --help)" ;;
        esac
        shift
    done
    [ -n "${HOME:-}" ] || die "HOME is not set"
    bin=${NAUVI_INSTALL_DIR:-$HOME/.local/bin}
    case $bin in /*) ;; *) die "NAUVI_INSTALL_DIR must be a full path, not $bin" ;; esac
    data=${XDG_DATA_HOME:-$HOME/.local/share}
    home=$data/nauvi-blood entry=$data/applications/nauvi-blood.desktop icon=$data/icons/hicolor/256x256/apps/nauvi-blood.png
    case $(uname -m) in arm64 | aarch64) arch=arm64 ;; x86_64 | amd64) arch=x86_64 ;; *) die "there is no build for $(uname -m)" ;; esac
    case $(uname -s) in
    Darwin)
        os=macos
        apps=${NAUVI_APP_DIR:-/Applications}
        [ -n "${NAUVI_APP_DIR:-}" ] || [ -w /Applications ] || apps=$HOME/Applications
        home=$apps/nauvi-blood.app
        [ "$arch" = arm64 ] || die "Blood has no build for a Mac with an Intel processor" ;;
    Linux) os=linux ;;
    *) die "$(uname -s) is not supported here; Windows has install.ps1" ;;
    esac
    menus() { if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database "$data/applications" >/dev/null 2>&1 || true; fi; }

    if [ $how = uninstall ]; then
        for f in "$home" "$bin/nauvi-blood" "$bin/nauvi-blood-desktop" "$entry" "$icon"; do
            if [ -e "$f" ] || [ -L "$f" ]; then rm -rf "$f"; echo "removed $f"; fi
        done
        [ $os = macos ] || menus
        echo "Your settings were kept."
        return 0
    fi

    tmp=$(mktemp -d "${TMPDIR:-/tmp}/nauvi-blood.XXXXXX")
    trap 'rm -rf "$tmp"' EXIT
    trap 'exit 130' INT TERM
    if [ $how = build ]; then
        here=$(cd "$(dirname "$0")" && pwd)
        [ -x "$here/scripts/package.sh" ] || die "--build needs the whole repository, and this file in it"
        "$here/scripts/package.sh" | tee "$tmp/said"
        package=$(tail -1 "$tmp/said")
        [ -f "$package" ] || die "the build failed"
    elif [ $how = release ]; then
        command -v curl >/dev/null || die "curl is needed (for example: sudo apt install curl)"
        base=$releases/latest/download
        [ -z "${NAUVI_VERSION:-}" ] || base=$releases/download/$NAUVI_VERSION
        get() { curl -fsSL --proto '=https' --proto-redir '=https' -o "$tmp/$1" "$base/$1" || die "cannot download $base/$1"; }
        get SHA256SUMS
        # The sums name the package, version and all.
        read -r want name <<EOF || true
$(grep "  nauvi-blood-[A-Za-z0-9._-]*-$os-$arch\.tar\.gz\$" "$tmp/SHA256SUMS")
EOF
        [ -n "$name" ] || die "the release has no package for $os on $arch; ./install.sh --build makes one here"
        get "$name"
        package=$tmp/$name
        if command -v sha256sum >/dev/null; then got=$(sha256sum "$package"); else got=$(shasum -a 256 "$package"); fi
        [ -n "$want" ] && [ "$want" = "${got%% *}" ] || die "$(basename "$package") is not the file that SHA256SUMS names; nothing was installed"
    fi
    mkdir "$tmp/x"
    tar -xzf "$package" -C "$tmp/x" || die "cannot read $package"
    from=$(ls -d "$tmp"/x/*)
    [ $os = linux ] || from=$from/nauvi-blood.app
    [ -d "$from" ] || die "$package is not a package for $os"

    # Copied beside the old one first, so a full disk leaves that one as it was.
    mkdir -p "$(dirname "$home")" "$bin"
    rm -rf "$home.new"; cp -R "$from" "$home.new"
    rm -rf "$home"; mv "$home.new" "$home"
    if [ $os = macos ]; then
        ln -sf "$home/Contents/Resources/nauvi" "$bin/nauvi-blood"
        [ $cli = 0 ] || echo "note: on macOS the command line is part of the app, so the app is installed too"
        echo "Installed $home. Start it with: open \"$home\""
    else
        ln -sf "$home/nauvi" "$bin/nauvi-blood"
        if [ $cli = 1 ]; then
            # An app that was here before goes, with its menu entry.
            rm -rf "$home/nauvi-desktop" "$home/fonts" "$bin/nauvi-blood-desktop" "$entry" "$icon"
            menus
        else
            ln -sf "$home/nauvi-desktop" "$bin/nauvi-blood-desktop"
            mkdir -p "$(dirname "$entry")" "$(dirname "$icon")"
            cp "$home/icon.png" "$icon"
            cat > "$entry" <<EOF
[Desktop Entry]
Type=Application
Name=nauvi (Blood)
Comment=Kubernetes IDE, the experimental port to Blood
Exec="$home/nauvi-desktop" %u
TryExec=$home/nauvi-desktop
Icon=nauvi-blood
StartupWMClass=nauvi-desktop
Terminal=false
Categories=Development;
MimeType=x-scheme-handler/nauvi;
EOF
            menus
            echo "Installed the app in $home: \"nauvi (Blood)\" in the menu, or nauvi-blood-desktop."
            # A desktop has these; a server or a container may not.
            lack=$(ldd "$home/nauvi-desktop" 2>/dev/null | sed -n 's/^[[:space:]]*\([^ ]*\) => not found.*/\1/p' | tr '\n' ' ')
            [ -z "$lack" ] || echo "warning: the app cannot start without $lack(on Debian or Ubuntu: sudo apt install libwayland-client0 libxcb1 libxcb-randr0 libxkbcommon0 libharfbuzz0b libfontconfig1 libfreetype6)" >&2
            # The window draws with Vulkan.
            if [ -z "$(find /usr/share/vulkan/icd.d /etc/vulkan/icd.d -name "*.json" 2>/dev/null)" ]; then echo "warning: no Vulkan driver found; on Debian or Ubuntu: sudo apt install mesa-vulkan-drivers" >&2; fi
        fi
    fi
    echo "Installed the command $bin/nauvi-blood ($("$bin/nauvi-blood" --build 2>/dev/null | head -1))"
    case ":$PATH:" in *":$bin:"*) ;; *) echo "warning: $bin is not on your PATH" >&2 ;; esac
}

install_nauvi "$@"
