#!/usr/bin/env bash
# Installs KDE Expressive, switches to it and keeps its colors matched to the wallpaper.
# Run it again to update, or to change between dark and light.
# Usage: ./install.sh [dark|light]
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-}
if [[ -z $mode ]]; then
    # Without a choice, an update keeps the mode in use.
    [[ $(kreadconfig6 --group General --key ColorScheme) == ExpressiveLight ]] && mode=light || mode=dark
fi
[[ $mode == dark || $mode == light ]] || { sed -n '2,4s/^# //p' "$0"; exit 1; }

missing=()
for program in python3 matugen node ksvgtopng plasma-apply-colorscheme plasma-apply-cursortheme kwriteconfig6 gdbus busctl; do
    command -v "$program" >/dev/null || missing+=("$program")
done
[[ -d /usr/share/union/styles/breeze ]] || missing+=(union)
compgen -G "/usr/lib*/qt6/plugins/org.kde.kdecoration3/org.kde.kwin.aurorae.so" >/dev/null \
    || compgen -G "/usr/lib/*/qt6/plugins/org.kde.kdecoration3/org.kde.kwin.aurorae.so" >/dev/null || missing+=(aurorae)
if ((${#missing[@]})); then
    echo "Missing: ${missing[*]}. The README lists what to install." >&2
    exit 1
fi

gtk=()
if [[ -e /usr/share/themes/adw-gtk3/gtk-3.0/gtk.css ]]; then
    gtk=(--gtk)
else
    echo "Leaving GTK apps as they are, because the adw-gtk3 theme is not installed."
fi

./kde-expressive --follow --apply --mode "$mode" "${gtk[@]}"
systemctl --user try-restart plasma-plasmashell  # the panel remembers old shapes
echo "Done. Reopen your apps to see all of it. Keep this folder: KDE Expressive runs from here."
