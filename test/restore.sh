#!/usr/bin/env bash
# Exercise real KConfig files with stand-ins for the desktop.
set -euo pipefail
cd "$(dirname "$0")/.."
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
export HOME=$home XDG_CACHE_HOME=$home/cache XDG_CONFIG_HOME=$home/.config XDG_DATA_HOME=$home/.local/share PATH=$home/bin:$PATH
mkdir -p "$HOME/bin" "$XDG_CONFIG_HOME/gtk-4.0" "$XDG_DATA_HOME/kde-expressive"
cat > "$HOME/bin/desktop" <<'STUB'
#!/usr/bin/env bash
echo "${0##*/} $*" >> "$HOME/calls"
case ${0##*/} in
    kwriteconfig6)
        /usr/bin/kwriteconfig6 "$@" || exit 1
        if [[ -n $interrupt && $* == *"$interrupt"* ]]; then kill -TERM "$PPID"; fi ;;
    plasma-apply-colorscheme) kwriteconfig6 --group General --key ColorScheme "$1" ;;
    plasma-apply-desktoptheme) kwriteconfig6 --file plasmarc --group Theme --key name "$1" ;;
    kscreen-doctor) echo '{"outputs":[{"enabled":true,"priority":2,"scale":1,"size":{"width":1080,"height":1920}},{"enabled":true,"priority":1,"scale":1,"size":{"width":1920,"height":1080}}]}' ;;
    busctl)
        if [[ -f $HOME/restarting ]]; then rm "$HOME/restarting"; exit 1; fi
        if [[ $* == *ListActivities ]]; then echo '{"data":[["one"]]}'; exit; fi
        if [[ -f $HOME/bing ]]; then
            echo '{"data":[{"Provider":{"data":"bing"},"wallpaperPlugin":{"data":"org.kde.potd"}}]}'
            exit
        fi
        echo '{"data":[{"Image":{"data":"file:///tmp/unused"},"wallpaperPlugin":{"data":"org.kde.slideshow"}}]}' | sed "s|/tmp/unused|$HOME/image.png|" ;;
esac
STUB
chmod +x "$HOME/bin/desktop"
for command in systemctl gdbus busctl kscreen-doctor plasma-apply-{colorscheme,desktoptheme,cursortheme}; do
    ln -s desktop "$HOME/bin/$command"
done
magick -size 12x12 xc:red "$HOME/image.png"
printf '[Choices]\ncursor=n\n' > "$XDG_DATA_HOME/kde-expressive/choices"
printf '[General]\nColorScheme=Custom\nfont=Sans,11\nAccentColor=1,2,3\n[Icons]\nTheme=Papirus\n[KDE]\nwidgetStyle=Fusion\n' > "$XDG_CONFIG_HOME/kdeglobals"
printf '[ColorEffects:Inactive]\nChangeSelectionColor=true\n' > "$XDG_CONFIG_HOME/dolphinrc"
printf "@import \"base.css\";\r\n/* kde-expressive.css was removed */" > "$HOME/original"
cp "$HOME/original" "$HOME/style"
ln -s "$HOME/style" "$XDG_CONFIG_HOME/gtk-4.0/gtk.css"
ln -s desktop "$HOME/bin/kwriteconfig6"
if interrupt="widgetStyle Union" ./install.sh light --yes; then exit 1; fi
rm "$HOME/bin/kwriteconfig6"
printf "[org.kde.kdecoration2]\ntheme=Custom\nlibrary=custom.library\n" > "$XDG_CONFIG_HOME/kwinrc"
ln -s desktop "$HOME/bin/kwriteconfig6"
if interrupt="library org.kde.kwin.aurorae" ./install.sh light --yes; then exit 1; fi
rm "$HOME/bin/kwriteconfig6"
./install.sh light --yes
grep -Fxq "@import 'kde-expressive.css';" "$HOME/style"
# A hard stop while refreshing the active palette must not replace the saved scheme.
kwriteconfig6 --group General --key ColorScheme ExpressiveLightPending
# Picture of the Day reports a provider instead of an Image URL.
touch "$HOME/bing"
cache=$XDG_CACHE_HOME/plasma_engine_potd
mkdir -p "$cache"
cp "$HOME/image.png" "$cache/apod"
echo '{}' > "$cache/apod.json"
# Without the details next to it, Plasma is still writing the picture.
echo partial > "$cache/bing:1920:1080"
if ./kde-expressive --follow --apply 2>"$HOME/error"; then exit 1; fi
grep -q 'Picture of the Day is not cached' "$HOME/error"
magick "$HOME/image.png" "jpg:$cache/bing:1920:1080"
echo '{}' > "$cache/bing:1920:1080.json"
# A second screen that stands upright gets a picture of its own, here a newer one.
magick -size 12x12 xc:green "jpg:$cache/bing:1080:1920"
echo '{}' > "$cache/bing:1080:1920.json"
touch -d '+1 minute' "$cache/bing:1080:1920"
./install.sh dark --yes
grep -Fq "$cache/bing:1920:1080 " "$XDG_DATA_HOME/union/styles/kde-expressive/source.txt"
: > "$HOME/calls"
magick -size 12x12 xc:blue "jpg:$cache/bing:1920:1080"
./kde-expressive --sync --gtk --no-cursor
# The downloads are watched, so the check every minute is not needed.
grep -q '^PathChanged=%C/plasma_engine_potd$' "$XDG_CONFIG_HOME/systemd/user/kde-expressive.path"
if grep -qx 'systemctl --user start kde-expressive.timer' "$HOME/calls"; then exit 1; fi
grep -q '^plasma-apply-colorscheme ExpressiveDark' "$HOME/calls"
rm "$HOME/bing"
grep -qx ColorScheme=Custom "$XDG_DATA_HOME/kde-expressive/previous"
# A stop between truncating the cache and writing its contents.
stamp=$XDG_DATA_HOME/union/styles/kde-expressive/source.txt
: > "$stamp"
./kde-expressive --sync --gtk --no-cursor
grep -q '^dark ' "$stamp"
# Even with a matching cache, finish a switch interrupted before Plasma read the new colors.
kwriteconfig6 --group General --key ColorScheme ExpressiveDarkPending
./kde-expressive --sync --gtk --no-cursor
grep -qx ColorScheme=ExpressiveDark "$XDG_CONFIG_HOME/kdeglobals"
if grep -q '^plasma-apply-colorscheme Breeze' "$HOME/calls"; then exit 1; fi
# Two different wallpapers can give exactly the same colors.
cp "$HOME/image.png" "$HOME/second.png"
sed -i 's/image.png/second.png/' "$HOME/bin/desktop"
# Plasma may be restarting when the new wallpaper triggers the service.
touch "$HOME/restarting"
./kde-expressive --sync --gtk --no-cursor
python3 -c 'import json, sys; assert json.load(open(sys.argv[1]))["image"] == sys.argv[2]' \
    "$XDG_DATA_HOME/kde-expressive/colors.json" "$HOME/second.png"
ln -s desktop "$HOME/bin/kwriteconfig6"
kwriteconfig6 --group General --key ColorScheme ExpressiveDarkPending
if interrupt="unionStyle --delete" ./uninstall.sh; then exit 1; fi
rm "$HOME/bin/kwriteconfig6"
./uninstall.sh
grep -qx ChangeSelectionColor=true "$XDG_CONFIG_HOME/dolphinrc"
for setting in ColorScheme=Custom font=Sans,11 AccentColor=1,2,3 Theme=Papirus widgetStyle=Fusion; do
    grep -qx "$setting" "$XDG_CONFIG_HOME/kdeglobals"
done
cmp "$HOME/original" "$HOME/style"
# A second uninstall has no saved settings and must leave Dolphin alone.
kwriteconfig6 --file dolphinrc --group ColorEffects:Inactive --key ChangeSelectionColor false
./uninstall.sh
grep -qx ChangeSelectionColor=false "$XDG_CONFIG_HOME/dolphinrc"
grep -qx library=custom.library "$XDG_CONFIG_HOME/kwinrc"
# Older versions did not save the Dolphin setting, so there it is always ours.
kwriteconfig6 --file "$XDG_DATA_HOME/kde-expressive/previous" --group Previous --key ColorScheme Custom
./uninstall.sh
if grep -q ChangeSelectionColor "$XDG_CONFIG_HOME/dolphinrc"; then exit 1; fi

# A managed, read-only stylesheet must not stop installation or be rewritten on removal.
chmod 444 "$HOME/style"
before=$(stat -c %i "$HOME/style")
./kde-expressive --color 112233 --gtk --no-cursor
./uninstall.sh
[[ $(stat -c %i "$HOME/style") == "$before" ]]
cmp "$HOME/original" "$HOME/style"
