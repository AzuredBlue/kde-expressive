#!/usr/bin/env python3
"""Folder icons in the color of the wallpaper, on top of the icons in use now, such as Papirus.

Makes one small icon theme that draws only the folders and takes everything else from those icons, which stay as
they are. KDE colors the folders itself, so nothing has to run when the wallpaper changes.
"""
import configparser
import os
import subprocess
from pathlib import Path

# The symbols are Google's Material icons (Apache-2.0), on a 24px grid.
SYMBOLS = {
    # The last two are Dolphin, in the taskbar and the menu.
    "folder inode-directory folder-open org.kde.dolphin system-file-manager": "",
    "folder-documents": "M14 2H6c-1.1 0-1.99.9-1.99 2L4 20c0 1.1.89 2 1.99 2H18c1.1 0 2-.9 2-2V8l-6-6zm2 16H8v-2h8v2zm0-4H8v-2h8v2zm-3-5V3.5L18.5 9H13z",
    "folder-download folder-downloads": "M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z",
    "folder-music folder-sound": "M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z",
    "folder-pictures folder-picture folder-images folder-image": "M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z",
    "folder-videos folder-video": "M17 10.5V7c0-.55-.45-1-1-1H4c-.55 0-1 .45-1 1v10c0 .55.45 1 1 1h12c.55 0 1-.45 1-1v-3.5l4 4v-11l-4 4z",
    "user-home folder-home": "M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z",
    "user-desktop folder-desktop": "M21 2H3c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h7v2H8v2h8v-2h-2v-2h7c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 14H3V4h18v12z",
    "folder-publicshare folder-public": "M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z",
    "folder-templates": "M11.99 18.54l-7.37-5.73L3 14.07l9 7 9-7-1.63-1.27-7.38 5.74zM12 16l7.36-5.73L21 9l-9-7-9 7 1.63 1.27L12 16z",
    "folder-projects folder-development folder-script": "M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z",
    "folder-favorites": "M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z",
}

# The colors that Dolphin offers for a folder. KDE would show the plain folder for any "folder-..." missing here.
COLORS = {
    "red": "#e5584f", "orange": "#ee8a3a", "yellow": "#e3b92f", "green": "#58ab5c", "cyan": "#35b0b8", "blue": "#4f8fea",
    "violet": "#9a6be0", "magenta": "#d95fa8", "brown": "#a5795c", "grey": "#8d9199", "black": "#4a4d55",
}

# A little of the text color sets the folders apart from the tile of a selected file: darker than the accent in dark
# mode and lighter in light mode.
# KDE replaces this style sheet with the color scheme. Other programs, such as GTK apps, use the colors written here.
SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">
 <style id="current-color-scheme" type="text/css">.ColorScheme-Accent{{color:#8f7fd6}}.ColorScheme-HighlightedText{{color:#1f1540}}</style>
 <path class="ColorScheme-Accent" fill="currentColor" d="{back}"/>
 <path class="ColorScheme-HighlightedText" fill="currentColor" fill-opacity="0.2" d="{back}"/>
 <path fill-opacity="0.3" d="{back}"/>
 <rect class="ColorScheme-Accent" fill="currentColor" x="4" y="20" width="56" height="36" rx="8"/>
 <rect class="ColorScheme-HighlightedText" fill="currentColor" fill-opacity="0.2" x="4" y="20" width="56" height="36" rx="8"/>
 <path class="ColorScheme-HighlightedText" fill="currentColor" transform="{place}" d="{symbol}"/>
</svg>
"""
# The panel's "Peek at Desktop" button. Without it, KDE would show the desktop folder there.
SYMBOLIC = """<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="-4 -4 32 32">
 <style id="current-color-scheme" type="text/css">.ColorScheme-Text{{color:#808080}}</style>
 <path class="ColorScheme-Text" fill="currentColor" d="{symbol}"/>
</svg>
"""
PLACES = {"places": "translate(21.2 27.2) scale(0.9)", "small": "translate(16.4 22.4) scale(1.3)"}  # bigger symbols in small icons
BACK = "M12 8H23C25 8 26.6 8.8 28 10.2L31.8 14H52A8 8 0 0 1 60 22V40H4V16A8 8 0 0 1 12 8Z"

theme = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "icons/kde-expressive"


def base():
    """The icons to put the folders on: those in use now, or the ones from last time when that is KDE Expressive itself."""
    name = subprocess.run(["kreadconfig6", "--group", "Icons", "--key", "Theme", "--default", "breeze"],
                          check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
    if name != "kde-expressive":
        return name
    index = configparser.ConfigParser()
    index.read(theme / "index.theme")
    return index["Icon Theme"]["Inherits"].split(",")[0]


def main():
    inherits = base()
    for folder, place in PLACES.items():
        (theme / folder).mkdir(parents=True, exist_ok=True)
        for names, symbol in SYMBOLS.items():
            for name in names.split():
                (theme / folder / f"{name}.svg").write_text(SVG.format(back=BACK, place=place, symbol=symbol))
        (theme / folder / "user-desktop-symbolic.svg").write_text(SYMBOLIC.format(symbol=SYMBOLS["user-desktop folder-desktop"]))
        plain = SVG.format(back=BACK, place=place, symbol="")
        for name, color in COLORS.items():
            (theme / folder / f"folder-{name}.svg").write_text(plain.replace("currentColor", color))
    (theme / "index.theme").write_text(f"""[Icon Theme]
Name=Expressive
Comment=Folders in the color of the wallpaper, on top of {inherits}
Inherits={inherits},hicolor
FollowsColorScheme=true
Directories=small,places

[small]
Context=Places
Size=22
MinSize=16
MaxSize=24
Type=Scalable

[places]
Context=Places
Size=64
MinSize=25
MaxSize=512
Type=Scalable
""")
    changer = next((path for path in Path("/usr").glob("lib*/**/plasma-changeicons")), None)
    if not changer or subprocess.run([changer, "kde-expressive"]).returncode:
        return print("Made the icons. Choose Expressive in System Settings, under Icons.")
    print(f"Folders now follow the wallpaper. All other icons still come from {inherits}.")


if __name__ == "__main__":
    main()
