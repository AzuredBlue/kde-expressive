#!/usr/bin/env bash
# Stops KDE Expressive, switches back to the theme from before it and deletes the files that KDE Expressive made.
set -euo pipefail
config=${XDG_CONFIG_HOME:-$HOME/.config}
data=${XDG_DATA_HOME:-$HOME/.local/share}

by_hand() { echo "Could not switch back by itself: choose another theme in System Settings, under $1."; }

# What was in use before KDE Expressive, or the second argument if that was not saved.
previous() {
    local value
    value=$(kreadconfig6 --file "$data/kde-expressive/previous" --group Previous --key "$1")
    echo "${value:-$2}"
}
# Writes the saved value of a key in kdeglobals, or deletes the key if it had none.
restore() {
    local value
    value=$(previous "$2" "")
    if [[ -n $value ]]; then
        kwriteconfig6 --file kdeglobals --group "$1" --key "$2" "$value"
    else
        kwriteconfig6 --file kdeglobals --group "$1" --key "$2" --delete
    fi
}

for unit in kde-expressive.path kde-expressive.timer; do systemctl --user disable --now $unit 2>/dev/null || true; done
systemctl --user stop kde-expressive.service 2>/dev/null || true
rm -f "$config"/systemd/user/kde-expressive.{path,timer,service}
systemctl --user daemon-reload || true

# Only switch away from the parts that still use KDE Expressive.
scheme=$(kreadconfig6 --group General --key ColorScheme)
if [[ $scheme == ExpressiveDark || $scheme == ExpressiveLight ]]; then
    restore General AccentColor
    restore General accentColorFromWallpaper
    plasma-apply-colorscheme "$(previous ColorScheme "Breeze${scheme#Expressive}")" || by_hand Colors
fi
for key in LookAndFeelPackage DefaultLightLookAndFeel DefaultDarkLookAndFeel; do
    if [[ $(kreadconfig6 --group KDE --key $key) == kde-expressive-* ]]; then restore KDE $key; fi
done
if [[ $(kreadconfig6 --file plasmarc --group Theme --key name) == kde-expressive ]]; then
    plasma-apply-desktoptheme "$(previous name default)" || by_hand "Plasma Style"
fi
if [[ $(kreadconfig6 --group KDE --key unionStyle) == kde-expressive ]]; then
    restore KDE unionStyle
    if [[ $(kreadconfig6 --group KDE --key widgetStyle) == Union ]]; then
        kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle "$(previous widgetStyle Breeze)"
    fi
fi
kwriteconfig6 --file dolphinrc --group ColorEffects:Inactive --key ChangeSelectionColor --delete
titlebar=(--file kwinrc --group org.kde.kdecoration2)
if [[ $(kreadconfig6 "${titlebar[@]}" --key theme) == kwin4_decoration_kde_expressive ]]; then
    kwriteconfig6 "${titlebar[@]}" --key library "$(previous library org.kde.breeze)"
    kwriteconfig6 "${titlebar[@]}" --key theme "$(previous theme Breeze)"
    gdbus call --session --dest org.kde.KWin --object-path /KWin --method org.kde.KWin.reconfigure >/dev/null \
        || by_hand "Window Decorations"
fi
konsole=(--file konsolerc --group "Desktop Entry" --key DefaultProfile)
if [[ $(kreadconfig6 "${konsole[@]}") == Expressive.profile ]]; then
    kwriteconfig6 "${konsole[@]}" --delete
fi
if [[ $(kreadconfig6 --file "$config/gtk-3.0/settings.ini" --group Settings --key gtk-theme-name) == Expressive* ]]; then
    gdbus call --session --dest org.kde.kded6 --object-path /modules/gtkconfig --method org.kde.GtkConfig.setGtkTheme "$(previous gtk-theme-name Breeze)" >/dev/null \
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

if [[ $(kreadconfig6 --file kcminputrc --group Mouse --key cursorTheme) == kde-expressive-cursors ]]; then
    plasma-apply-cursortheme "$(previous cursorTheme breeze_cursors)" || by_hand Cursors
fi

profile=$data/konsole/Expressive.profile
if cmp -s "$profile" <(printf '[General]\nName=Expressive\nParent=FALLBACK/\n\n[Appearance]\nColorScheme=Expressive\n'); then
    rm "$profile"
elif [[ -e $profile ]]; then
    sed -i '/^ColorScheme=Expressive$/d' "$profile"
    echo "Kept the Konsole profile that you changed: $profile"
fi

rm -rf "$data/union/styles/kde-expressive" "$data/plasma/desktoptheme/kde-expressive" "$data/kwin/decorations/kwin4_decoration_kde_expressive" \
    "$data"/themes/Expressive{Dark,Light} "$data/icons/kde-expressive" "$data/kde-expressive" \
    "$data"/plasma/look-and-feel/kde-expressive-{dark,light} "$HOME"/.icons/kde-expressive-cursors{,.new}
rmdir "$HOME/.icons" 2>/dev/null || true
rm -f "$data"/color-schemes/Expressive{Dark,Light}.colors "$data"/org.kde.syntax-highlighting/themes/kde-expressive-{dark,light}.theme \
    "$data/konsole/Expressive.colorscheme" "$config/gtk-4.0/kde-expressive.css"
echo "Done. Reopen your apps. You can delete this folder now."
