#!/bin/sh
set -eu

OWNER="ItzMeShadow999"
REPO="badgemaxxer"
TAG="${BADGEMAXXER_TAG:-}"
RELEASES="https://github.com/$OWNER/$REPO/releases"
DIR="${BADGEMAXXER_DIR:-$HOME/BadgeMaxxer}"
FILES="BadgeMaxxer.py lib/secret_store.py lib/auto_install.py lib/tray.py lib/icon.png Watcher/stream_watcher.py Watcher/watcher_voice.py Watcher/watcher_common.py Streamer/Streamer.js Streamer/package.json GameTime/GameTime.py GameTime/StandIns.py GameTime/StandInsTermux.js Server/server.py"
PACKAGES="websockets davey"

if [ -t 1 ]; then
    YELLOW="$(printf '\033[33m')"; GREEN="$(printf '\033[32m')"; RED="$(printf '\033[31m')"; RESET="$(printf '\033[0m')"
else
    YELLOW=""; GREEN=""; RED=""; RESET=""
fi

step() { printf '  %s%s%s\n' "$YELLOW" "$1" "$RESET"; }
ok()   { printf '  %s%s%s\n' "$GREEN" "$1" "$RESET"; }
bad()  { printf '  %s%s%s\n' "$RED" "$1" "$RESET" >&2; }

fetch() {
    if command -v curl >/dev/null 2>&1; then
        curl -fsSL -H "User-Agent: BadgeMaxxer-installer" -o "$2" "$1"
    else
        wget -q --header="User-Agent: BadgeMaxxer-installer" -O "$2" "$1"
    fi
}

sha256() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | cut -d ' ' -f 1
    else
        shasum -a 256 "$1" | cut -d ' ' -f 1
    fi
}

find_python() {
    for candidate in python3 python; do
        if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

drop_downloads() {
    for leftover in $FILES; do rm -f "$DIR/$leftover.download"; done
}

resolve_tag() {
    if [ -n "$TAG" ]; then
        echo "$TAG"
        return 0
    fi
    if command -v curl >/dev/null 2>&1; then
        latest="$(curl -fsSIL -o /dev/null -w '%{url_effective}' -H "User-Agent: BadgeMaxxer-installer" "$RELEASES/latest")" || return 1
    else
        latest="$(wget -S --spider --header="User-Agent: BadgeMaxxer-installer" "$RELEASES/latest" 2>&1 | tr -d '\r' | sed -n 's|.*\(/releases/tag/[A-Za-z0-9._-]*\).*|\1|p' | tail -n 1)"
    fi
    case "$latest" in
        */releases/tag/?*) echo "${latest##*/releases/tag/}" ;;
        *) return 1 ;;
    esac
}

is_termux() {
    [ -n "${TERMUX_VERSION:-}" ] && return 0
    case "${PREFIX:-}" in *com.termux*) return 0 ;; esac
    return 1
}

ensure_termux_packages() {
    need=""
    if ! command -v python3 >/dev/null 2>&1 && ! command -v python >/dev/null 2>&1; then
        need="$need python"
    elif ! ls "${PREFIX:-}"/lib/python3*/ensurepip/_bundled/pip-*.whl >/dev/null 2>&1; then
        need="$need python-ensurepip-wheels"
    fi
    if ! command -v curl >/dev/null 2>&1 && ! command -v wget >/dev/null 2>&1; then
        need="$need curl"
    fi
    if [ -n "$need" ]; then
        if ! command -v pkg >/dev/null 2>&1; then
            bad "Missing packages:$need. Run: pkg install$need"
            return 0
        fi
        step "Installing Termux packages:$need ..."
        if ! pkg install -y $need; then
            bad "pkg could not install:$need. Run it yourself: pkg install$need"
            return 0
        fi
        ok "Termux packages installed:$need"
    fi
    step "Plain Termux cannot run the Streamer (no Android build of node-av), use proot-distro Debian for Streaming"
}

node_too_old() {
    node_version="$(node --version 2>/dev/null | sed 's/^v//')"
    node_major="${node_version%%.*}"
    node_minor="${node_version#*.}"
    node_minor="${node_minor%%.*}"
    case "$node_major.$node_minor" in
        .*|*.|*[!0-9.]*) return 1 ;;
    esac
    [ "$node_major" -lt 22 ] || { [ "$node_major" -eq 22 ] && [ "$node_minor" -lt 18 ]; }
}

check_macos_tools() {
    need=""
    if ! command -v node >/dev/null 2>&1 || node_too_old; then
        need="$need node"
    fi
    if ! command -v ffmpeg >/dev/null 2>&1; then
        need="$need ffmpeg"
    fi
    if [ -n "$need" ]; then
        # Homebrew's installer stops on Intel Macs, an existing brew still works there
        if [ "$(uname -m)" = "x86_64" ] && [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" != "1" ] && ! command -v brew >/dev/null 2>&1; then
            step "Streaming needs Node.js 22.18 or newer (https://nodejs.org) and ffmpeg with libx264 (https://ffmpeg.org/download.html). Homebrew does not install on Intel Macs any more."
        else
            step "Streaming needs Node.js 22.18 or newer and ffmpeg. Install with Homebrew (https://brew.sh): brew install$need"
        fi
    fi
}

ensure_system_packages() {
    if is_termux; then
        ensure_termux_packages
        return 0
    fi
    if [ "$(uname -s)" = "Darwin" ]; then
        check_macos_tools
        return 0
    fi
    command -v apt-get >/dev/null 2>&1 || return 0
    need=""
    if ! command -v python3 >/dev/null 2>&1; then
        need="$need python3 python3-venv"
    elif ! python3 -c 'import venv, ensurepip' >/dev/null 2>&1; then
        need="$need python3-venv"
    fi
    if ! command -v curl >/dev/null 2>&1 && ! command -v wget >/dev/null 2>&1; then
        need="$need curl"
    fi
    if ! command -v ffmpeg >/dev/null 2>&1; then
        need="$need ffmpeg"
    fi
    if [ -n "$need" ]; then
        if [ "$(id -u)" -eq 0 ]; then
            sudo_cmd=""
        elif command -v sudo >/dev/null 2>&1; then
            sudo_cmd="sudo"
        else
            bad "Missing system packages:$need. Run as root: apt-get install$need"
            return 0
        fi
        step "Installing system packages:$need ..."
        if ! $sudo_cmd apt-get update -qq || ! $sudo_cmd apt-get install -y -qq $need; then
            bad "apt could not install:$need. Install them yourself: sudo apt install$need"
            return 0
        fi
        ok "System packages installed:$need"
    fi
    if command -v node >/dev/null 2>&1 && node_too_old; then
        step "Node.js v$node_version is too old for the Streamer (needs 22.18 or newer), BadgeMaxxer checks this again when you start Streaming"
    fi
}

install_badgemaxxer() {
    echo
    printf '  %sBadgeMaxxer installer%s\n' "$YELLOW" "$RESET"
    echo

    ensure_system_packages

    sums="$(mktemp)"
    trap 'rm -f "$sums"' EXIT
    ref="$(resolve_tag)" || ref=""
    case "$ref" in
        "")
            bad "Could not load release checksums, nothing was installed: could not find the latest release on github.com. Check your connection, or set BADGEMAXXER_TAG to a tag from the Releases page."
            return 1
            ;;
        *[!A-Za-z0-9._-]*)
            bad "Could not load release checksums, nothing was installed: invalid release tag '$ref'"
            return 1
            ;;
    esac
    base="https://raw.githubusercontent.com/$OWNER/$REPO/$ref"
    step "Release $ref, fetching SHA256SUMS ..."
    if ! fetch "$RELEASES/download/$ref/SHA256SUMS" "$sums" || ! grep -Eq '^[0-9a-fA-F]{64}[[:space:]]' "$sums"; then
        bad "Could not load release checksums, nothing was installed: SHA256SUMS of release $ref is missing or unreadable. Check that the tag exists on $RELEASES and that github.com is reachable."
        return 1
    fi

    if ! py="$(find_python)"; then
        bad "Python 3.9 or newer is required. Install it with your package manager (for example: sudo apt install python3 python3-venv, sudo dnf install python3 or sudo pacman -S python), on macOS from https://www.python.org/downloads/, then run this again."
        return 1
    fi

    if ! mkdir -p "$DIR/Watcher" "$DIR/lib" "$DIR/Streamer" "$DIR/GameTime"; then
        bad "Could not create $DIR"
        return 1
    fi

    for file in $FILES; do
        target="$DIR/$file"
        temp="$target.download"
        step "Fetching $file ...."
        mkdir -p "$(dirname "$target")"
        if ! fetch "$base/$file" "$temp"; then
            drop_downloads
            bad "Could not install $file : download failed"
            return 1
        fi
        expected=""
        cr="$(printf '\r')"
        while read -r hash name || [ -n "$hash" ]; do
            name="${name%"$cr"}"
            if [ "${name#\*}" = "$file" ]; then
                expected="$(printf '%s' "$hash" | tr 'A-F' 'a-f')"
                break
            fi
        done < "$sums"
        actual="$(sha256 "$temp")"
        if [ -z "$expected" ]; then
            drop_downloads
            bad "Could not install $file : no checksum listed for $file in SHA256SUMS"
            return 1
        fi
        if [ "$actual" != "$expected" ]; then
            drop_downloads
            bad "Could not install $file : checksum mismatch (expected $expected, got $actual)"
            return 1
        fi
        ok "Verified $file (sha256 $(printf '%.16s' "$actual")...)"
    done
    for file in $FILES; do
        mv -f "$DIR/$file.download" "$DIR/$file"
    done
    printf '%s\n' "$ref" > "$DIR/Server/installed_release" || true
    rm -f "$sums"
    ok "Files saved to $DIR (your session.json is never touched)"

    if ! "$DIR/.venv/bin/python" -m pip --version >/dev/null 2>&1 && ! "$py" -m venv --clear "$DIR/.venv"; then
        bad "Could not create a virtual environment in $DIR/.venv. On Debian or Ubuntu install python3-venv, on Termux python-ensurepip-wheels, then run this again."
        return 1
    fi
    # davey has no Android build, the Watcher runs in proot-distro Debian there
    if is_termux; then
        PACKAGES="websockets"
    fi
    # truststore needs Python 3.10, BadgeMaxxer runs without it
    if "$DIR/.venv/bin/python" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
        PACKAGES="$PACKAGES truststore"
    fi
    missing=""
    for pkg in $PACKAGES; do
        if ! "$DIR/.venv/bin/python" -c "import importlib.util, sys; sys.exit(importlib.util.find_spec('$pkg') is None)" >/dev/null 2>&1; then
            missing="$missing $pkg"
        fi
    done
    # watcher_voice.py needs davey 0.2.0 (prepare_transition), older installs keep 0.1.x otherwise
    case "$missing" in
        *davey*) ;;
        *) if ! is_termux && ! "$DIR/.venv/bin/python" -c 'import davey, sys; sys.exit(not hasattr(davey.DaveSession, "prepare_transition"))' >/dev/null 2>&1; then
               missing="$missing davey>=0.2.0"
           fi ;;
    esac
    if [ -z "$missing" ]; then
        ok "Python packages already installed: $PACKAGES"
    else
        step "Installing missing Python packages:$missing ..."
        if ! "$DIR/.venv/bin/python" -m pip install --quiet --disable-pip-version-check $missing; then
            bad "pip could not install every package, BadgeMaxxer will try again when it needs them."
        fi
    fi

    case "$START" in
        none)
            ok "Installed in $DIR"
            return 0
            ;;
        server)
            ok "Setting up the server mode"
            set -- "$DIR/Server/server.py" setup
            ;;
        *)
            ok "Starting BadgeMaxxer"
            set -- "$DIR/BadgeMaxxer.py"
            ;;
    esac
    echo
    cd "$DIR"
    if (exec </dev/tty) 2>/dev/null; then
        exec "$DIR/.venv/bin/python" "$@" </dev/tty
    fi
    exec "$DIR/.venv/bin/python" "$@"
}

START="menu"
for arg in "$@"; do
    case "$arg" in
        --server) START="server" ;;
        --no-start) START="none" ;;
        *)
            bad "Unknown option $arg, nothing was installed. Use --server (set up the server mode) or --no-start (install only)."
            exit 2
            ;;
    esac
done

install_badgemaxxer
