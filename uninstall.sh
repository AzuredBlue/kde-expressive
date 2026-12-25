#!/usr/bin/env bash
# Stops KDE Expressive, switches back to Breeze and deletes the files that KDE Expressive made.
set -euo pipefail
config=${XDG_CONFIG_HOME:-$HOME/.config}
data=${XDG_DATA_HOME:-$HOME/.local/share}

by_hand() { echo "Could not switch back by itself: choose another theme in System Settings, under $1."; }

for unit in kde-expressive.path kde-expressive.timer; do systemctl --user disable --now $unit 2>/dev/null || true; done
rm -f "$config"/systemd/user/kde-expressive.{path,timer,service}
systemctl --user daemon-reload || true

# Only switch away from the parts that still use KDE Expressive.
scheme=$(kreadconfig6 --group General --key ColorScheme)
case $scheme in
    ExpressiveDark) plasma-apply-colorscheme BreezeDark || by_hand Colors ;;
    ExpressiveLight) plasma-apply-colorscheme BreezeLight || by_hand Colors ;;
esac
if [[ $(kreadconfig6 --file plasmarc --group Theme --key name) == kde-expressive ]]; then
    plasma-apply-desktoptheme default || by_hand "Plasma Style"
fi
if [[ $(kreadconfig6 --group KDE --key unionStyle) == kde-expressive ]]; then
    kwriteconfig6 --file kdeglobals --group KDE --key unionStyle --delete
    kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
fi
kwriteconfig6 --file dolphinrc --group ColorEffects:Inactive --key ChangeSelectionColor --delete
titlebar=(--file kwinrc --group org.kde.kdecoration2)
if [[ $(kreadconfig6 "${titlebar[@]}" --key theme) == kwin4_decoration_kde_expressive ]]; then
    kwriteconfig6 "${titlebar[@]}" --key library org.kde.breeze
    kwriteconfig6 "${titlebar[@]}" --key theme Breeze
    gdbus call --session --dest org.kde.KWin --object-path /KWin --method org.kde.KWin.reconfigure >/dev/null \
        || by_hand "Window Decorations"
fi
konsole=(--file konsolerc --group "Desktop Entry" --key DefaultProfile)
if [[ $(kreadconfig6 "${konsole[@]}") == Expressive.profile ]]; then
    kwriteconfig6 "${konsole[@]}" --delete
fi
if [[ $(kreadconfig6 --file "$config/gtk-3.0/settings.ini" --group Settings --key gtk-theme-name) == Expressive* ]]; then
    gdbus call --session --dest org.kde.kded6 --object-path /modules/gtkconfig --method org.kde.GtkConfig.setGtkTheme Breeze >/dev/null \
        || by_hand "Application Style, GNOME/GTK"
fi
if [[ -e $config/gtk-4.0/gtk.css ]]; then
    sed -i --follow-symlinks "/@import 'kde-expressive.css';/d" "$config/gtk-4.0/gtk.css"
fi

if [[ $(kreadconfig6 --group Icons --key Theme) == kde-expressive ]]; then
    icons=$(sed -n 's/^Inherits=\([^,]*\).*/\1/p' "$data/icons/kde-expressive/index.theme")
    changer=$(compgen -G "/usr/lib*/plasma-changeicons" || compgen -G "/usr/lib*/libexec/plasma-changeicons" || true)
    "${changer%%$'\n'*}" "$icons" || by_hand Icons
fi

profile=$data/konsole/Expressive.profile
if cmp -s "$profile" <(printf '[General]\nName=Expressive\nParent=FALLBACK/\n\n[Appearance]\nColorScheme=Expressive\n'); then
    rm "$profile"
elif [[ -e $profile ]]; then
    sed -i '/^ColorScheme=Expressive$/d' "$profile"
    echo "Kept the Konsole profile that you changed: $profile"
fi

rm -rf "$data/union/styles/kde-expressive" "$data/plasma/desktoptheme/kde-expressive" "$data/kwin/decorations/kwin4_decoration_kde_expressive" \
    "$data"/themes/Expressive{Dark,Light} "$data/icons/kde-expressive" "$data/kde-expressive"
rm -f "$data"/color-schemes/Expressive{Dark,Light}.colors "$data"/org.kde.syntax-highlighting/themes/kde-expressive-{dark,light}.theme \
    "$data/konsole/Expressive.colorscheme" "$config/gtk-4.0/kde-expressive.css"
echo "Done. Reopen your apps. You can delete this folder now."
