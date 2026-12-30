#!/usr/bin/env python3
"""Material icons in the color of the wallpaper, on top of the icons in use now, such as Papirus.

Makes one small icon theme that draws folders, files, drives, messages and power buttons. It takes everything else from
those icons, which stay as they are. KDE colors them itself. Only light mode needs softer folders and
files than KDE offers, so kde-expressive draws those again when the wallpaper changes.
"""
import argparse
import configparser
import math
import os
import re
import shutil
import subprocess
import sys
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

# The other icons use Material Symbols, the files in material/symbols.
# The buttons of the logout and lock screens, each on a shape of its own: number of waves, their depth and symbol.
POWER = {
    "system-shutdown system-shutdown-update": (12, 0.12, "power_settings_new"),
    "system-reboot system-reboot-update": (9, 0.14, "restart_alt"),
    "system-suspend system-suspend-uninhibited": (4, 0.22, "bedtime"),
    "system-suspend-inhibited": (4, 0.22, "bedtime_off"),
    "system-suspend-hibernate system-hibernate": (6, 0.16, "mode_cool"),
    "system-log-out": (5, 0.14, "logout"),
    "system-lock-screen": (7, 0.14, "lock"),
    "system-switch-user": (8, 0.14, "group"),
    "dialog-cancel": (0, 0, "close"),
}
# The signs in message boxes: number of waves, their depth, large and small symbol, and color.
MESSAGES = {
    "dialog-information": (0, 0, "info_i", "info", "Accent"),
    "dialog-question": (8, 0.14, "question_mark", "question_mark", "Accent"),
    "dialog-warning": (3, 0.2, "priority_high", "warning", "NeutralText"),
    "dialog-error": (12, 0.12, "priority_high", "error", "NegativeText"),
}
# File types by the group that the system puts them in, and what else goes on the same tile.
FILES = {
    "text-x-generic text-x-generic-template": "notes",
    "x-office-document": "article",
    "x-office-spreadsheet application-vnd.sqlite3": "table_chart",
    "x-office-presentation": "slideshow",
    "x-office-calendar": "calendar_month",
    "x-office-address-book": "contacts",
    "application-pdf": "picture_as_pdf",
    "image-x-generic": "image",
    "audio-x-generic": "music_note",
    "video-x-generic": "movie",
    "font-x-generic": "font_download",
    "package-x-generic application-vnd.android.package-archive": "folder_zip",
    "application-x-executable": "deployed_code",
    "text-x-script": "code",
    "text-html": "html",
    "media-optical": "album",
    "application-octet-stream application-x-zerosize application-x-trash": "draft",
}
# The system names no group for most code. Nearly all text/x-... types are code, except these.
PROSE = "authors changelog copying credits install log markdown microdvd mpsub nfo readme ssa subviewer tex texinfo"
CODE = "application-json application-xml application-yaml application-toml text-xml text-css text-javascript text-rust"
# KDE also uses these for longer names that are missing here, such as "drive-harddisk-usb". So no "phone", which would
# replace "phone-battery-low".
DRIVES = {
    "drive-harddisk drive-harddisk-root drive-partition": "hard_drive",
    "drive-removable-media drive-removable-media-usb drive-removable-media-usb-pendrive": "usb",
    "drive-optical media-optical media-optical-audio media-optical-data media-optical-dvd media-optical-video": "album",
    "network-workgroup network-server": "lan",
    "user-trash user-trash-full": "delete",
}
# System Settings uses the text color even on the selected row, where the accent disappears.
SETTINGS = {
    "preferences-desktop": "tune",
    "preferences-desktop-keyboard": "keyboard",
    "preferences-desktop-mouse": "mouse",
    "preferences-desktop-touchscreen": "touch_app",
    "preferences-desktop-sound": "volume_up",
    "preferences-desktop-display": "desktop_windows",
    "preferences-desktop-accessibility": "accessibility_new",
    "preferences-system-bluetooth": "bluetooth",
    "preferences-system-disks": "storage",
    "preferences-system-network": "wifi",
    "preferences-online-accounts": "manage_accounts",
    "preferences-desktop-wallpaper": "wallpaper",
    "preferences-desktop-theme-global": "palette",
    "preferences-desktop-font": "text_fields",
    "preferences-desktop-animations": "animation",
    "preferences-desktop-notification-bell": "notifications",
    "preferences-desktop-default-applications": "apps",
    "preferences-system-windows": "select_window",
    "preferences-desktop-activities": "dashboard",
    "preferences-desktop-search": "search",
    "preferences-desktop-user-password": "lock",
    "preferences-security": "shield",
    "kwalletmanager": "account_balance_wallet",
    "preferences-system-time": "schedule",
    "preferences-desktop-feedback": "feedback",
    "preferences-desktop-locale": "language",
    "tools-check-spelling": "spellcheck",
    "lighttable": "contrast",
    "ktip": "info",
    "preferences-system-power-management": "battery_saver",
    "preferences-system-users": "group",
    "system-run": "play_circle",
    "preferences-system-login": "login",
    "preferences-desktop-icons": "category",
    "preferences-desktop-effects": "auto_awesome",
    "preferences-desktop-color": "format_color_fill",
    "preferences-desktop-cursors": "arrow_selector_tool",
    "preferences-desktop-plasma-theme": "widgets",
    "preferences-desktop-theme-windowdecorations": "web_asset",
    "preferences-desktop-theme-applications": "style",
    "preferences-desktop-display-randr": "monitor",
    "preferences-desktop-keyboard-shortcut": "shift",
    "preferences-desktop-filetype-association": "file_present",
    "preferences-desktop-font-installer": "font_download",
    "preferences-desktop-gaming": "sports_esports",
    "preferences-desktop-baloo": "find_in_page",
    "preferences-desktop-thunderbolt": "bolt",
    "preferences-desktop-tablet": "draw",
    "preferences-desktop-touchpad": "touchpad_mouse",
    "preferences-desktop-gestures-touch": "swipe",
    "preferences-desktop-gestures-screenedges": "fit_screen",
    "preferences-desktop-virtual": "view_carousel",
    "preferences-security-firewall": "security",
    "preferences-system-windows-actions": "select_window",
    "preferences-system-tabbox": "stacks",
    "preferences-system-network-proxy": "alt_route",
    "preferences-system-network-connection": "router",
    "preferences-system-session-services": "settings_applications",
    "preferences-web-browser-shortcuts": "travel_explore",
    "preferences-desktop-user": "person",
    "preferences-desktop-peripherals": "devices",
    "preferences-desktop-multimedia": "video_library",
    "applications-all": "apps",
    "input-keyboard-virtual": "keyboard_alt",
    "plasma-search": "manage_search",
    "krunner": "search",
}
APPS = {
    "preferences-system": "settings",
    "kate": "edit_note",
    "utilities-terminal": "terminal",
    "accessories-calculator": "calculate",
    "ark": "folder_zip",
    "spectacle": "screenshot_region",
    "gwenview": "photo_library",
    "okular": "menu_book",
    "filelight": "pie_chart",
    "utilities-system-monitor": "monitoring",
    "kwrite": "description",
    "kolourpaint": "brush",
    "partitionmanager": "storage",
    "kmenuedit": "edit_square",
    "kfontview": "font_download",
    "hwinfo": "memory",
}
ACTIONS = {
    "application-menu": "menu",
    "show-menu": "menu",
    "open-menu-symbolic": "menu",
    "application-exit": "exit_to_app",
    "document-open-recent": "history",
    "document-open-folder": "folder",
    "document-new": "note_add",
    "document-open": "folder_open",
    "document-save": "save",
    "document-save-as": "save_as",
    "document-print": "print",
    "document-properties": "info",
    "document-close": "tab_close",
    "edit-copy": "content_copy",
    "edit-cut": "content_cut",
    "edit-paste": "content_paste",
    "edit-undo": "undo",
    "edit-redo": "redo",
    "edit-find": "search",
    "search": "search",
    "edit-find-replace": "find_replace",
    "edit-select-all": "select_all",
    "edit-delete": "delete_forever",
    "edit-rename": "drive_file_rename_outline",
    "edit-duplicate": "file_copy",
    "go-previous": "arrow_back",
    "go-next": "arrow_forward",
    "go-up": "arrow_upward",
    "go-home": "home",
    "view-list-icons": "grid_view",
    "view-list-details": "view_list",
    "view-list-tree": "account_tree",
    "view-refresh": "refresh",
    "view-hidden": "visibility_off",
    "view-visible": "visibility",
    "view-filter": "filter_alt",
    "view-sort": "sort",
    "zoom-in": "zoom_in",
    "zoom-out": "zoom_out",
    "tab-new": "new_window",
    "tab-close": "close",
    "window-close": "close",
    "dialog-close": "close",
    "window-new": "open_in_new",
    "configure": "settings",
    "dialog-ok": "check",
    "dialog-ok-apply": "check",
    "folder-new": "create_new_folder",
    "klipper-symbolic": "content_paste",
}
PARTS = ("folders", "power", "files", "drives", "messages", "interface")
# The colors that Dolphin offers for a folder. KDE would show the plain folder for any "folder-..." missing here.
COLORS = {
    "red": "#e5584f", "orange": "#ee8a3a", "yellow": "#e3b92f", "green": "#58ab5c", "cyan": "#35b0b8", "blue": "#4f8fea",
    "violet": "#9a6be0", "magenta": "#d95fa8", "brown": "#a5795c", "grey": "#8d9199", "black": "#4a4d55",
}

# Outline the silhouette behind both layers so it stays visible on an accent selection.
# Keep the face close to the accent for contrast with the small symbols.
# KDE replaces this style sheet with the color scheme. Other programs, such as GTK apps, use the colors written here.
FOLDER_TOP = "M12 8H23C25 8 26.6 8.8 28 10.2L31.8 14H52A8 8 0 0 1 60 22"
BACK = FOLDER_TOP + "V40H4V16A8 8 0 0 1 12 8Z"
SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">
 <style id="current-color-scheme" type="text/css">.ColorScheme-Accent{{color:#8f7fd6}}.ColorScheme-HighlightedText{{color:#1f1540}}</style>
 <path class="ColorScheme-HighlightedText" fill="none" stroke="currentColor" stroke-opacity="0.72" stroke-width="4" d="{top}V48A8 8 0 0 1 52 56H12A8 8 0 0 1 4 48V16A8 8 0 0 1 12 8Z"/>
 <path class="ColorScheme-Accent" fill="currentColor" d="{back}"/>
 <path class="ColorScheme-HighlightedText" fill="currentColor" fill-opacity="0.5" d="{back}"/>
 <rect class="ColorScheme-Accent" fill="currentColor" x="4" y="20" width="56" height="36" rx="8"/>
 <rect class="ColorScheme-HighlightedText" fill="currentColor" fill-opacity="0.08" x="4" y="20" width="56" height="36" rx="8"/>
 <path class="ColorScheme-HighlightedText" fill="currentColor" transform="{place}" d="{symbol}"/>
</svg>
"""
# Light mode: as soft as in the dark. The light edge only shows on an accent selection or a picture.
LIGHT = """<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">
 <style id="current-color-scheme" type="text/css">.ColorScheme-HighlightedText{{color:#ffffff}}</style>
 <path class="ColorScheme-HighlightedText" fill="none" stroke="currentColor" stroke-opacity="0.72" stroke-width="4" d="{top}V48A8 8 0 0 1 52 56H12A8 8 0 0 1 4 48V16A8 8 0 0 1 12 8Z"/>
 <path fill="{tab}" d="{back}"/>
 <rect fill="{front}" x="4" y="20" width="56" height="36" rx="8"/>
 <path fill="{sign}" transform="{place}" d="{symbol}"/>
</svg>
"""
STYLE = (
    '<style id="current-color-scheme" type="text/css">.ColorScheme-Accent{color:#8f7fd6}.ColorScheme-HighlightedText{color:#1f1540}'
    ".ColorScheme-Highlight{color:#6850a5}.ColorScheme-Background{color:#ffffff}.ColorScheme-Text{color:#808080}.ColorScheme-NeutralText{color:#c26a1c}.ColorScheme-NegativeText{color:#d0405a}</style>"
)
# The panel's "Peek at Desktop" button. Without it, KDE would show the desktop folder there.
SYMBOLIC = """<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="-4 -4 32 32">
 <style id="current-color-scheme" type="text/css">.ColorScheme-Text{{color:#808080}}</style>
 <path class="ColorScheme-Text" fill="currentColor" d="{symbol}"/>
</svg>
"""
PLACES = {"places": "translate(20 26)", "small": "translate(15.2 21.2) scale(1.4)"}  # bigger symbols in small icons

HERE = Path(__file__).resolve().parent
theme = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "icons/kde-expressive"


def wavy(waves, depth):
    """A circle of 60 with a soft wave around it, as path data."""
    points = []
    for i in range(180):
        angle = 2 * math.pi * i / 180
        radius = 30 * (1 - depth / 2 + depth / 2 * math.cos(waves * angle))
        points.append(f"{32 + radius * math.sin(angle):.2f} {32 - radius * math.cos(angle):.2f}")
    return "M" + "L".join(points) + "Z"


def symbol(name, color, size, middle, stroke=24):
    """One of Google's symbols, a little bolder by default."""
    svg = (HERE / f"material/symbols/{name}.svg").read_text()
    path = re.search(r' d="([^"]+)"', svg)[1]
    # Some of Google's 24px symbols use pixels directly, others a 960-unit grid with a negative origin.
    grid = 960 if 'viewBox="0 -960 960 960"' in svg else 24
    top = middle + size / 2 if grid == 960 else middle - size / 2
    stroke = stroke * grid / 960
    return (f'<path class="ColorScheme-{color}" fill="currentColor" stroke="currentColor" stroke-width="{stroke:g}" stroke-linejoin="round" '
            f'transform="translate({middle - size / 2:g} {top:g}) scale({size / grid:.5f})" d="{path}"/>')


def picture(size, *parts):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}">\n {STYLE}\n {"".join(parts)}\n</svg>\n'


def line(name, color="Text", size=20, stroke=24):
    """The small icon in menus, lists and sidebars: only the symbol."""
    return picture(22, symbol(name, color, size, 11, stroke))


def shape(path, name, color, on, size=34):
    return picture(64, f'<path class="ColorScheme-{color}" fill="currentColor" d="{path}"/>', symbol(name, on, size, 32))


def tile(name, colors=None):
    """A pale tile with the symbol in the strong color. Solid, so that the symbol also shows on the tile of a selected file."""
    if colors:  # fixed ones, so that it stays readable for the moment between a switch to dark mode and the next drawing
        sign = symbol(name, "Accent", 34, 32).replace("currentColor", colors["accent"])
        return picture(64, f'<rect fill="{colors["tile"]}" x="6" y="6" width="52" height="52" rx="14"/>', sign)
    layers = (f'<rect class="ColorScheme-{color}" fill="currentColor" fill-opacity="{strength}" x="6" y="6" width="52" height="52" rx="14"/>'
              for color, strength in (("Background", 1), ("Accent", 0.24)))
    return picture(64, *layers, symbol(name, "Accent", 34, 32))


def file_types():
    """Every file type that the system knows, with the symbol of its group.

    Each needs a file of its own, because KDE prefers the exact type from the icons underneath to a group from here.
    """
    groups = {name: sign for names, sign in FILES.items() for name in names.split()}
    types = dict(groups)
    folders = [theme.parents[1], *map(Path, (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"))]
    for folder in reversed(folders):  # the user's own last, so that they win
        known, chosen = folder / "mime/types", folder / "mime/generic-icons"
        if known.exists():
            for kind in known.read_text().split():
                if (group := kind.split("/")[0] + "-x-generic") in groups:
                    code = kind.startswith("text/x-") and kind.removeprefix("text/x-") not in PROSE.split()
                    types.setdefault(kind.replace("/", "-"), "code" if code else groups[group])
        if chosen.exists():
            for entry in chosen.read_text().split():
                kind, _, group = entry.partition(":")
                if group in groups:
                    types[kind.replace("/", "-")] = groups[group]
    types |= dict.fromkeys(CODE.split(), "code") | groups
    # Without its own "audio-volume-high", KDE takes "audio-x-generic" from here before it looks for the speaker in the
    # icons underneath. The same goes for video, image and text, so those four cannot be here.
    return {name: sign for name, sign in types.items() if name not in ("audio-x-generic", "video-x-generic", "image-x-generic", "text-x-generic")}


def installed():
    """The icon themes to choose from. Themes that only hold a cursor name no folders."""
    data = [str(theme.parents[1]), *(os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")]
    found = {}
    for folder in [Path.home() / ".icons", *(Path(place) / "icons" for place in data)]:
        for index in folder.glob("*/index.theme"):
            if re.search(r"^Directories\s*=\s*\S", index.read_text(errors="replace"), re.MULTILINE):
                found.setdefault(index.parent.name, index)
    return sorted(set(found) - {theme.name, "hicolor"}, key=str.lower)


def soft_colors():
    """The folders and files of light mode, from the installed colors of both modes."""
    def read(mode, group):
        scheme = configparser.ConfigParser()
        scheme.read(theme.parents[1] / f"color-schemes/Expressive{mode}.colors")
        return [int(value) for value in scheme[f"Colors:{group}"]["BackgroundNormal"].split(",")]

    def mix(first, second, share):
        return [a + (b - a) * share for a, b in zip(first, second)]

    def luminance(color):
        r, g, b = (c / 255 / 12.92 if c <= 10.31 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in color)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    accent, pastel, view = read("Light", "Selection"), read("Dark", "Selection"), read("Light", "View")
    # Pastel green and yellow are almost white, so they take more of the accent.
    share = next(share / 100 for share in range(10, 101)
                 if share == 100 or (luminance(view) + 0.05) / (luminance(mix(pastel, accent, share / 100)) + 0.05) >= 1.45)
    front = mix(pastel, accent, share)
    colors = {"front": front, "tab": mix(front, accent, 0.5), "sign": mix(accent, (0, 0, 0), 0.3), "accent": accent, "tile": mix(view, front, 0.6)}
    return {name: "#" + "".join(f"{round(c):02x}" for c in color) for name, color in colors.items()}


def draw(parts, light):
    """The small and the large icons of these parts, by name."""
    small, large = {}, {}
    colors = soft_colors() if light else {}
    if "folders" in parts:
        for icons, place in (small, PLACES["small"]), (large, PLACES["places"]):
            for names, sign in SYMBOLS.items():
                icons |= dict.fromkeys(names.split(), (LIGHT if light else SVG).format(top=FOLDER_TOP, back=BACK, place=place, symbol=sign or "M0 0", **colors))
            icons["user-desktop-symbolic"] = SYMBOLIC.format(symbol=SYMBOLS["user-desktop folder-desktop"])
            plain = SVG.format(top=FOLDER_TOP, back=BACK, place=place, symbol="M0 0")
            # With one color for everything, only black can set the tab apart.
            plain = plain.replace('class="ColorScheme-HighlightedText" fill="currentColor" fill-opacity="0.5"', 'fill-opacity="0.3"')
            icons |= {f"folder-{name}": plain.replace("currentColor", color) for name, color in COLORS.items()}
    if "power" in parts:
        for names, (waves, depth, sign) in POWER.items():
            for name in names.split():
                large[name] = shape(wavy(waves, depth), sign, "Accent", "HighlightedText")
                small[name] = small[f"{name}-symbolic"] = large[f"{name}-symbolic"] = line(sign)
    if "messages" in parts:
        for name, (waves, depth, sign, small_sign, color) in MESSAGES.items():
            large[name] = shape(wavy(waves, depth), sign, color, "Background")
            small[name] = line(small_sign, color)
            # Kirigami inline messages use emblems, even at small sizes on high-DPI screens.
            if name != "dialog-question":
                emblem = name.replace("dialog-", "emblem-")
                small[emblem] = large[emblem] = small[name]
            small[f"{name}-symbolic"] = large[f"{name}-symbolic"] = line(small_sign)
    if "files" in parts:
        for name, sign in file_types().items():
            large[name], small[name] = tile(sign, colors), line(sign, "Accent")
    if "drives" in parts:
        for names, sign in DRIVES.items():
            for name in names.split():
                large[name] = tile(sign, colors)
                small[name] = small[f"{name}-symbolic"] = large[f"{name}-symbolic"] = line(sign)
    if "interface" in parts:
        for name, sign in SETTINGS.items():
            small[name] = large[name] = line(sign)
        # Highlight and Background swap on selected rows. Accent would hide the symbol there.
        circle = wavy(0, 0)
        for name, sign in APPS.items():
            small[name] = shape(circle, sign, "Highlight", "Background", 40)
            large[name] = shape(circle, sign, "Highlight", "Background")
        for name, sign in ACTIONS.items():
            small[name] = large[name] = line(sign, size=22, stroke=12)
    return small, large


def redraw(light):
    """Draw the folders and files again, where they are in use. Tells whether any changed."""
    parts = [part for part, icon in {"folders": "folder", "files": "application-pdf", "drives": "drive-harddisk"}.items()
             if (theme / f"places/{icon}.svg").exists()]
    changed = False
    for folder, icons in zip(("small", "places"), draw(parts, light)):
        for name, content in icons.items():
            file = theme / folder / f"{name}.svg"
            if not file.exists() or file.read_text() != content:
                file.write_text(content)
                changed = True
    return changed


def in_use():
    return subprocess.run(["kreadconfig6", "--group", "Icons", "--key", "Theme", "--default", "breeze"],
                          check=True, stdout=subprocess.PIPE, text=True).stdout.strip()


def base():
    """The icons to build on: those in use now, or the ones from last time when that is KDE Expressive itself."""
    name = in_use()
    if name != "kde-expressive":
        return name
    index = configparser.ConfigParser()
    index.read(theme / "index.theme")
    return index["Icon Theme"]["Inherits"].split(",")[0]


def keep_specific(underneath, names, drawn):
    """KDE tries preferences-system-bluetooth before preferences-system-bluetooth-inactive underneath.
    Link the longer names here so they keep their original pictures, including status variants.
    """
    prefixes = tuple(name + "-" for name in names)
    roots = [Path.home() / ".icons", theme.parent, *(Path(d) / "icons" for d in
             (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"))]
    seen = {theme.name}
    pending = underneath.split(",")
    while pending:
        base = pending.pop(0)
        if base in seen:
            continue
        seen.add(base)
        folders = [root / base for root in roots if (root / base).is_dir()]
        index = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            index.read([folder / "index.theme" for folder in reversed(folders)])
        except (configparser.Error, UnicodeError):
            continue
        if "Icon Theme" not in index:
            continue
        settings = index["Icon Theme"]
        pending[:0] = [name.strip() for name in settings.get("Inherits", "").split(",") if name.strip()]
        matches = {}
        for directory in settings.get("Directories", "").split(","):
            directory = directory.strip()
            if not directory or not index.get(directory, "Size", fallback="").isdigit():
                continue
            size = index.getint(directory, "Size")
            for folder in folders:
                path = folder / directory
                if path.is_dir():
                    for file in os.listdir(path):
                        if file.startswith(prefixes) and file.endswith((".svg", ".svgz", ".png", ".xpm")) and (path / file).is_file():
                            matches.setdefault(Path(file).stem, []).append((size, path / file))
        for name, options in matches.items():
            if name not in drawn:
                for folder, target in (("small", 22), ("places", 48)):
                    _, icon = min(options, key=lambda pair: abs(pair[0] - target))
                    (theme / folder / icon.name).symlink_to(icon)
                drawn.add(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("icons", nargs="?", help="the icon theme for everything else, such as Papirus-Dark. Default: the one in use")
    parser.add_argument("--list", action="store_true", help="show the icon themes to choose from")
    parser.add_argument("--only", nargs="+", choices=PARTS, default=PARTS, help="draw only these, and leave the rest to the icons underneath")
    args = parser.parse_args()
    if args.list:
        return print("\n".join(installed()))
    if args.icons and args.icons not in installed():
        parser.error(f"no icon theme called {args.icons}. Choose one of: {', '.join(installed())}")
    inherits = args.icons or base()
    # Some themes, such as Adwaita, lack icons that KDE needs. KDE only looks in Breeze by itself for the theme in use.
    underneath = ",".join(dict.fromkeys([inherits, "breeze", "hicolor"]))
    mode = subprocess.run(["kreadconfig6", "--group", "General", "--key", "ColorScheme"], check=True, stdout=subprocess.PIPE, text=True).stdout
    small, large = draw(args.only, light=mode.startswith("ExpressiveLight"))
    for folder, icons in ("small", small), ("places", large):
        shutil.rmtree(theme / folder, ignore_errors=True)  # what an earlier run made
        (theme / folder).mkdir(parents=True)
        for name, content in icons.items():
            (theme / folder / f"{name}.svg").write_text(content)
    if "interface" in args.only:
        keep_specific(underneath, SETTINGS | APPS | ACTIONS, set(small) | set(large))
    (theme / "index.theme").write_text(f"""[Icon Theme]
Name=Expressive
Comment=Material icons in the color of the wallpaper, on top of {inherits}
Inherits={underneath}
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
    # Open apps keep the old pictures of a theme that is already active, so go through the icons underneath.
    steps = [inherits, theme.name] if in_use() == theme.name else [theme.name]
    if not changer or any(subprocess.run([changer, name]).returncode for name in steps):
        return print("Made the icons. Choose Expressive in System Settings, under Icons.", file=sys.stderr)
    print(f"The Material icons now follow the wallpaper. All other icons still come from {inherits}.")


if __name__ == "__main__":
    main()
