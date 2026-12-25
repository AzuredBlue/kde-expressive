#!/usr/bin/env bash
# Renders the galleries with KDE Expressive in throwaway homes, so the real desktop is never touched.
# Usage: test/render.sh out-dir [color]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$1"
out=$(cd "$1" && pwd)
color=${2:-#6750a4}
homes=$(mktemp -d)
cleanup() {
    # Programs that the private sessions started on demand outlive them.
    for process in /proc/[0-9]*; do
        if grep -qzs "^XDG_RUNTIME_DIR=$homes/" "$process/environ"; then kill "${process#/proc/}" 2>/dev/null || true; fi
    done
    rm -rf "$homes"
}
trap cleanup EXIT

cmake -S "$here" -B "$out/build" -DCMAKE_BUILD_TYPE=Release >/dev/null
cmake --build "$out/build" >/dev/null

ulimit -c 0
export QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME=kde QT_FORCE_STDERR_LOGGING=1
export UNION_STYLE_NAME=kde-expressive UNION_DISABLE_STYLE_CACHE=1

render() {
    local mode=$1 home=$homes/$1 failed=0
    export HOME=$home XDG_CONFIG_HOME=$home/config XDG_DATA_HOME=$home/data XDG_CACHE_HOME=$home/cache
    mkdir -p "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME"
    "$here/../kde-expressive" --color "$color" --mode "$mode" >/dev/null
    cp "$XDG_DATA_HOME/color-schemes/Expressive${mode^}.colors" "$XDG_CONFIG_HOME/kdeglobals"
    printf '\n[Icons]\nTheme=breeze%s\n' "$([[ $mode == dark ]] && echo -dark)" >>"$XDG_CONFIG_HOME/kdeglobals"
    printf '[Wallet]\nEnabled=false\n' >"$XDG_CONFIG_HOME/kwalletrc"
    rm -f "$out/$mode.png" "$out/$mode-quick.png"
    timeout 20 "$out/build/gallery" -style Union "$out/$mode.png" &
    local widgets=$!
    timeout 20 "$out/build/gallery-more" -style Union "$out/$mode-more.png" || failed=1
    # Union paints QtQuick controls with shaders, which need a GPU: use an invisible KWin on a private bus.
    mkdir -m 700 "$home/run"
    XDG_RUNTIME_DIR=$home/run QT_QUICK_CONTROLS_STYLE=org.kde.union timeout 30 dbus-run-session -- \
        kwin_wayland --virtual --no-lockscreen --no-global-shortcuts --socket kde-expressive-test --exit-with-session \
        "env QT_QPA_PLATFORM=wayland qml6 $here/gallery.qml -- $out/$mode-quick.png" >"$home/kwin.log" 2>&1 || true
    [[ -e $out/$mode-quick.png ]] || tail -20 "$home/kwin.log"
    wait "$widgets" || failed=1
    ls "$out/$mode.png" "$out/$mode-more.png" "$out/$mode-quick.png" || failed=1
    return $failed
}

render dark & dark=$!
render light & light=$!
status=0
wait $dark || status=1
wait $light || status=1
exit $status
