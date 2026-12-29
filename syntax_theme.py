"""Builds the KDE Expressive editor theme for Kate, KWrite and other apps with KDE's text editor.

With automatic theme selection, which is their default, these apps pick the theme whose background
equals the color scheme's. Without a match they fall back to Breeze's grey.
"""
import json

# Hues for code. Lightness comes from the accent, so contrast stays the same in every scheme.
HUES = {"green": "#4caf50", "orange": "#ff9800", "blue": "#2196f3", "pink": "#e91e63", "teal": "#009688"}

STYLES = {
    "Normal": "on_surface", "Operator": "on_surface_variant", "Variable": "on_surface", "Extension": "teal",
    "Keyword": "primary bold", "ControlFlow": "primary bold", "Import": "primary bold", "Preprocessor": "pink",
    "Function": "blue", "BuiltIn": "blue", "DataType": "teal", "Attribute": "teal", "Others": "teal",
    "String": "green", "Char": "green", "VerbatimString": "green", "SpecialString": "green", "SpecialChar": "orange",
    "DecVal": "orange", "BaseN": "orange", "Float": "orange", "Constant": "orange",
    "Comment": "on_surface_variant italic", "Documentation": "on_surface_variant italic", "CommentVar": "teal",
    "Annotation": "pink", "RegionMarker": "primary", "Information": "blue", "Warning": "orange",
    "Alert": "error bold underline", "Error": "error underline",
}

EDITOR = {
    "BackgroundColor": "surface", "CodeFolding": "surface_container_highest", "BracketMatching": "bracket",
    "CurrentLine": "surface_container_low", "IconBorder": "surface_container_low", "IndentationLine": "outline_variant",
    "LineNumbers": "on_surface_variant", "CurrentLineNumber": "primary", "MarkBookmark": "primary",
    "MarkBreakpointActive": "error", "MarkBreakpointReached": "orange", "MarkBreakpointDisabled": "outline",
    "MarkExecution": "outline", "MarkWarning": "orange", "MarkError": "error", "ModifiedLines": "orange",
    "ReplaceHighlight": "tertiary_container", "SavedLines": "green", "SearchHighlight": "tertiary_container",
    "TextSelection": "secondary_container", "Separator": "surface_container", "SpellChecking": "error",
    "TabMarker": "outline_variant", "TemplateBackground": "surface_container_low",
    "TemplatePlaceholder": "surface_container_high", "TemplateFocusedPlaceholder": "secondary_container",
    "TemplateReadOnlyPlaceholder": "surface_container", "WordWrapMarker": "surface_container",
}


# Terminal colors: black, red, green, yellow, blue, magenta, cyan, white
TERMINAL = ("surface_container_highest", "error", "green", "orange", "blue", "pink", "teal", "on_surface_variant")
TERMINAL_INTENSE = ("grey", "error", "green", "orange", "blue", "pink", "teal", "on_surface")


def palette(roles, tint):
    # The accent of a green wallpaper is so light that every hue would turn white.
    base = "#" + "".join(f"{min(int(roles['primary'][i:i + 2], 16), 200):02x}" for i in (1, 3, 5))
    # ANSI bright black is often used for muted text. Keep it between the outline and ANSI white.
    grey = "#" + "".join(
        f"{round(0.4 * int(roles['outline'][i:i + 2], 16) + 0.6 * int(roles['on_surface_variant'][i:i + 2], 16)):02x}"
        for i in (1, 3, 5)
    )
    return roles | {"grey": grey} | {hue: tint(base, value, 0.1, 1) for hue, value in HUES.items()}


def terminal(roles, name, tint):
    """A color scheme for Konsole and the terminal inside Dolphin and Kate."""
    colors = palette(roles, tint)
    entries = {"Background": "surface_container_low", "BackgroundIntense": "surface_container_low", "Foreground": "on_surface", "ForegroundIntense": "on_surface"}
    entries |= {f"Color{i}": role for i, role in enumerate(TERMINAL)}
    entries |= {f"Color{i}Intense": role for i, role in enumerate(TERMINAL_INTENSE)}
    out = [f"[General]\nDescription={name}\nOpacity=1\n"]
    for key, role in entries.items():
        out.append(f"[{key}]\nColor={','.join(str(int(colors[role][i:i + 2], 16)) for i in (1, 3, 5))}\n")
    return "\n".join(out)


def shared(roles, tint):
    """All colors for other programs."""
    colors = palette(roles, tint)
    return dict(sorted(roles.items())) | {"terminal": [colors[role] for role in TERMINAL + TERMINAL_INTENSE]}


def matugen(both, mode, source, image):
    """The input for matugen json, with real light and dark values for each role."""
    colors = {}
    for variant, palette in both.items():
        roles = dict(palette)
        roles.update({f"color{i}": value for i, value in enumerate(roles.pop("terminal"))})
        roles.update(surface_variant=roles["surface_container_highest"], surface_tint=roles["primary"],
                     shadow="#000000", scrim="#000000", source_color="#" + source.lstrip("#"))
        for key, value in roles.items():
            colors.setdefault(key, {})[variant] = {"color": value}
    for variants in colors.values():
        variants["default"] = variants[mode]
    return dict(colors=colors, mode=mode, is_dark_mode=mode == "dark", image=image)


def build(roles, name, tint):
    colors = palette(roles, tint)
    # Matched brackets keep their syntax color, unlike selected text.
    surface, selection = colors["surface"], colors["secondary_container"]
    colors["bracket"] = "#" + "".join(
        f"{(3 * int(surface[i:i + 2], 16) + 2 * int(selection[i:i + 2], 16)) // 5:02x}" for i in (1, 3, 5)
    )
    styles = {}
    for style, spec in STYLES.items():
        role, *flags = spec.split()
        styles[style] = {"text-color": colors[role], "selected-text-color": colors["on_surface"]} | {flag: True for flag in flags}
    # KDE gives TODO, HACK and NOTE fixed colors, which are hard to read on a light background.
    alerts = {f"Alert Level {level}": {"text-color": colors[f"on_{role}"], "background-color": colors[role],
                                       "selected-text-color": colors["on_surface"]}
              for level, role in ((1, "error_container"), (2, "tertiary_container"), (3, "secondary_container"))}
    return json.dumps({
        "metadata": {"name": name, "revision": 1, "license": "SPDX-License-Identifier: BSD-2-Clause"},
        "text-styles": styles,
        "editor-colors": {key: colors[role] for key, role in EDITOR.items()},
        "custom-styles": {"Alerts": alerts},
    }, indent=4) + "\n"
