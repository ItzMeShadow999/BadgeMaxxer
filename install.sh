#!/bin/sh
set -eu

OWNER="ItzMeShadow999"
REPO="badgemaxxer"
TAG="${BADGEMAXXER_TAG:-}"
RELEASES="https://github.com/$OWNER/$REPO/releases"
DIR="${BADGEMAXXER_DIR:-$HOME/BadgeMaxxer}"
FILES="BadgeMaxxer.py lib/secret_store.py lib/auto_install.py lib/tray.py lib/icon.png Watcher/stream_watcher.py Watcher/watcher_voice.py Watcher/watcher_common.py Streamer/Streamer.js Streamer/streamer_login.py Streamer/package.json GameTime/GameTime.py GameTime/standins_login.py GameTime/StandIns.py GameTime/StandInsTermux.js Server/server.py"
PACKAGES="websockets davey"
TOTAL_STEPS=4
PENDING=0
BAR_W=20
DONE_BYTES=0
TOTAL_BYTES=0
BG_PID=""

UTF=1
case "${LC_ALL:-${LC_CTYPE:-${LANG:-}}}" in C|POSIX) UTF=0 ;; esac

if [ -t 1 ]; then
    GOLD="$(printf '\033[38;2;237;203;64m')"; GRAY="$(printf '\033[90m')"; WHITE="$(printf '\033[37m')"; YELLOW="$(printf '\033[33m')"; GREEN="$(printf '\033[32m')"
    RED="$(printf '\033[31m')"; DIM="$(printf '\033[2m')"; BOLD="$(printf '\033[1m')"; RESET="$(printf '\033[0m')"
else
    GOLD=""; GRAY=""; WHITE=""; YELLOW=""; GREEN=""; RED=""; DIM=""; BOLD=""; RESET=""
fi

step() { clear_progress; printf '  %s..%s  %s%s%s\n' "$DIM" "$RESET" "$YELLOW" "$1" "$RESET"; }
ok()   { clear_progress; printf '  %sok%s  %s%s%s\n' "$GREEN" "$RESET" "$GREEN" "$1" "$RESET"; }
bad()  { clear_progress; printf '  %s!!%s  %s%s%s\n' "$RED" "$RESET" "$RED" "$1" "$RESET" >&2; }
info() { clear_progress; printf '      %s%s%s\n' "$DIM" "$1" "$RESET"; }

rule() { printf '  %s--------------------------------------------%s\n' "$GOLD" "$RESET"; }

header() {
    echo
    rule
    printf '  %s%sBadgeMaxxer installer%s\n' "$BOLD" "$GOLD" "$RESET"
    rule
}

section() {
    clear_progress
    printf '\n  %s%s[%s/%s]%s %s%s%s\n' "$BOLD" "$GOLD" "$1" "$TOTAL_STEPS" "$RESET" "$BOLD" "$2" "$RESET"
}

file_ok() {
    clear_progress
    printf '  %sok%s  %s%2d/%d%s  %-28s %ssha256 %s...%s\n' "$GREEN" "$RESET" "$DIM" "$1" "$2" "$RESET" "$3" "$DIM" "$4" "$RESET"
}

set_spin() {
    if [ "$UTF" = 1 ]; then
        case $(($1 % 10)) in
            0) SPIN="⠋" ;; 1) SPIN="⠙" ;; 2) SPIN="⠹" ;; 3) SPIN="⠸" ;; 4) SPIN="⠼" ;;
            5) SPIN="⠴" ;; 6) SPIN="⠦" ;; 7) SPIN="⠧" ;; 8) SPIN="⠇" ;; *) SPIN="⠏" ;;
        esac
    else
        case $(($1 % 4)) in
            0) SPIN="|" ;; 1) SPIN="/" ;; 2) SPIN="-" ;; *) SPIN="\\" ;;
        esac
    fi
}

mb() {
    hundredths=$((($1 * 100 + 524288) / 1048576))
    printf '%d.%02d' $((hundredths / 100)) $((hundredths % 100))
}

size_str() {
    if [ "$1" -lt 1048576 ]; then
        printf '%d KB' $((($1 + 512) / 1024))
    else
        tenths=$((($1 * 10 + 524288) / 1048576))
        printf '%d.%d MB' $((tenths / 10)) $((tenths % 10))
    fi
}

rep_str() {
    REP=""; n="$2"
    while [ "$n" -gt 0 ]; do REP="$REP$1"; n=$((n - 1)); done
}

draw_bar() {
    set_spin "$4"
    cols="$(tput cols 2>/dev/null)" || cols=80
    case "$cols" in ''|*[!0-9]*) cols=80 ;; esac
    if [ "$UTF" = 1 ]; then fill="█"; empty="░"; else fill="#"; empty="-"; fi
    idx="$5"
    if [ "$idx" -gt "$6" ]; then idx="$6"; fi
    count_txt="$idx/$6"
    name="$3"
    if [ -z "$name" ]; then name="files"; fi
    room=$((cols - 4 - 9 - 5 - ${#count_txt} - 1))
    if [ "$room" -ge 1 ]; then name="$(printf '%s' "$name" | cut -c "1-$room")"; else name=""; fi

    if [ "$2" -gt 0 ]; then
        done_b="$1"
        if [ "$done_b" -gt "$2" ]; then done_b="$2"; fi
        pct=$((done_b * 100 / $2))
        right="  $(printf '%3d' "$pct")%  $(size_str "$done_b") / $(size_str "$2")"
    else
        pct=$((($5 - 1) * 100 / $6))
        if [ "$pct" -gt 100 ]; then pct=100; fi
        right="  $(printf '%3d' "$pct")%  $(size_str "$1")"
    fi
    barw=$((cols - 4 - ${#right} - 2))
    if [ "$barw" -lt 10 ]; then barw=10; fi
    filled=$((pct * barw / 100))
    rep_str "$fill" "$filled"; bar_a="$REP"
    rep_str "$empty" $((barw - filled)); bar_b="$REP"
    bar="${GOLD}${bar_a}${GRAY}${bar_b}${RESET}"
    if [ "$PENDING" = 1 ]; then printf '\033[1A'; fi
    printf '\r\033[2K  %s%s%s %sFetching %s.... %s%s\n\033[2K    %s%s%s%s%s' \
        "$GOLD" "$SPIN" "$RESET" "$WHITE" "$name" "$count_txt" "$RESET" "$bar" "$RESET" "$GRAY" "$right" "$RESET"
    PENDING=1
}

clear_progress() {
    if [ "$PENDING" = 1 ]; then
        printf '\r\033[2K\033[1A\r\033[2K'
        PENDING=0
    fi
}

hide_cursor() { if [ -t 1 ]; then printf '\033[?25l'; fi; }
show_cursor() { if [ -t 1 ]; then printf '\033[?25h'; fi; }

cleanup() {
    if [ -n "$BG_PID" ]; then kill "$BG_PID" 2>/dev/null || true; fi
    show_cursor
    rm -f "${sums:-}"
}

get_size() {
    if command -v curl >/dev/null 2>&1; then
        len="$(curl -fsSIL -H "User-Agent: BadgeMaxxer-installer" "$1" 2>/dev/null | tr -d '\r' | sed -n 's/^[[:space:]]*[Cc][Oo][Nn][Tt][Ee][Nn][Tt]-[Ll][Ee][Nn][Gg][Tt][Hh]:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | tail -n 1)"
    else
        len="$(wget -S --spider --header="User-Agent: BadgeMaxxer-installer" "$1" 2>&1 | tr -d '\r' | sed -n 's/^[[:space:]]*[Cc][Oo][Nn][Tt][Ee][Nn][Tt]-[Ll][Ee][Nn][Gg][Tt][Hh]:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | tail -n 1)"
    fi
    echo "${len:-0}"
}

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
    header

    section 1 "Checking system"
    ensure_system_packages
    ok "System check done"

    sums="$(mktemp)"
    trap cleanup EXIT
    trap 'exit 130' INT TERM

    section 2 "Resolving release"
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
    ok "Release $ref, checksums loaded"

    if ! py="$(find_python)"; then
        bad "Python 3.9 or newer is required. Install it with your package manager (for example: sudo apt install python3 python3-venv, sudo dnf install python3 or sudo pacman -S python), on macOS from https://www.python.org/downloads/, then run this again."
        return 1
    fi
    ok "Python found: $py"

    section 3 "Downloading and verifying files"
    if ! mkdir -p "$DIR/Watcher" "$DIR/lib" "$DIR/Streamer" "$DIR/GameTime"; then
        bad "Could not create $DIR"
        return 1
    fi

    if [ -t 1 ]; then
        step "Measuring download size ..."
        unknown=0
        for file in $FILES; do
            size="$(get_size "$base/$file")" || size=0
            case "$size" in ''|*[!0-9]*) size=0 ;; esac
            if [ "$size" -le 0 ]; then unknown=1; fi
            TOTAL_BYTES=$((TOTAL_BYTES + size))
        done
        if [ "$unknown" = 1 ]; then TOTAL_BYTES=0; fi
        if [ "$TOTAL_BYTES" -gt 0 ]; then
            ok "Download size: $(mb "$TOTAL_BYTES") MB"
        else
            info "Download size unknown, showing downloaded MB only"
        fi
        hide_cursor
    fi

    total=0
    for file in $FILES; do total=$((total + 1)); done
    index=0
    frame=0
    for file in $FILES; do
        index=$((index + 1))
        target="$DIR/$file"
        temp="$target.download"
        mkdir -p "$(dirname "$target")"
        if [ -t 1 ]; then
            fetch "$base/$file" "$temp" &
            BG_PID=$!
            draw_bar "$DONE_BYTES" "$TOTAL_BYTES" "$file" "$frame" "$index" "$total"
            while kill -0 "$BG_PID" 2>/dev/null; do
                cur="$({ wc -c < "$temp"; } 2>/dev/null)" || cur=0
                cur=$((cur + 0))
                draw_bar $((DONE_BYTES + cur)) "$TOTAL_BYTES" "$file" "$frame" "$index" "$total"
                frame=$((frame + 1))
                sleep 0.1
            done
            if wait "$BG_PID"; then fetched=1; else fetched=0; fi
            BG_PID=""
        else
            if fetch "$base/$file" "$temp"; then fetched=1; else fetched=0; fi
        fi
        if [ "$fetched" = 0 ]; then
            show_cursor
            drop_downloads
            bad "Could not install $file : download failed"
            return 1
        fi
        got="$({ wc -c < "$temp"; } 2>/dev/null)" || got=0
        DONE_BYTES=$((DONE_BYTES + got))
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
        file_ok "$index" "$total" "$file" "$(printf '%.16s' "$actual")"
        if [ -t 1 ]; then
            frame=$((frame + 1))
            draw_bar "$DONE_BYTES" "$TOTAL_BYTES" "" "$frame" "$((index + 1))" "$total"
            sleep 0.1
        fi
    done
    for file in $FILES; do
        mv -f "$DIR/$file.download" "$DIR/$file"
    done
    show_cursor
    printf '%s\n' "$ref" > "$DIR/Server/installed_release" || true
    rm -f "$sums"
    ok "$total files saved to $DIR"
    info "Your session.json is never touched"

    section 4 "Preparing Python environment"
    if ! "$DIR/.venv/bin/python" -m pip --version >/dev/null 2>&1 && ! "$py" -m venv --clear "$DIR/.venv"; then
        bad "Could not create a virtual environment in $DIR/.venv. On Debian or Ubuntu install python3-venv, on Termux python-ensurepip-wheels, then run this again."
        return 1
    fi
    if is_termux; then
        PACKAGES="websockets"
    fi
    if "$DIR/.venv/bin/python" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
        PACKAGES="$PACKAGES truststore"
    fi
    missing=""
    for pkg in $PACKAGES; do
        if ! "$DIR/.venv/bin/python" -c "import importlib.util, sys; sys.exit(importlib.util.find_spec('$pkg') is None)" >/dev/null 2>&1; then
            missing="$missing $pkg"
        fi
    done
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
        else
            ok "Python packages installed:$missing"
        fi
    fi

    echo
    rule
    case "$START" in
        none)
            ok "Installed in $DIR"
            info "Start it later with: cd $DIR && .venv/bin/python BadgeMaxxer.py"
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
