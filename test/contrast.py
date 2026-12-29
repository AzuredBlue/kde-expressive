"""Check the KDE colors applications actually read, including slots reused by Union."""
import configparser
import json
import runpy
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
theme = runpy.run_path(str(root / "kde-expressive"))


def luminance(rgb):
    def linear(channel):
        c = int(channel) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    channels = [int(rgb[i:i + 2], 16) for i in (1, 3, 5)] if rgb.startswith("#") else rgb.split(",")
    r, g, b = map(linear, channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(first, second):
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


def check(seed):
    both = {mode: theme["material_roles"](seed, "expressive", mode) for mode in ("light", "dark")}
    for mode in both:
        terminal = configparser.ConfigParser()
        terminal.read_string(theme["syntax_theme"].terminal(both[mode], "Test", theme["tint"]))
        ratio = contrast(terminal["Color0Intense"]["Color"], terminal["Background"]["Color"])
        if ratio < 4.5:
            yield f"{seed} {mode} Konsole bright black: {ratio:.2f}:1"

        editor = json.loads(theme["syntax_theme"].build(both[mode], "Test", theme["tint"]))
        for style in ("Comment", "Operator", "Normal"):
            ratio = contrast(editor["text-styles"][style]["text-color"], editor["editor-colors"]["BracketMatching"])
            if ratio < 4.5:
                yield f"{seed} {mode} Kate {style} on matched bracket: {ratio:.2f}:1"

        scheme = configparser.ConfigParser()
        scheme.read_string(theme["color_scheme"](both, mode))
        for group, labels in {
            "Window": ("Normal", "Inactive", "Link"),
            "View": ("Normal", "Inactive", "Link"),
            "Selection": ("Normal", "Visited", "Link"),
            "Tooltip": ("Normal", "Link", "Negative", "Neutral", "Positive"),
        }.items():
            colors = scheme[f"Colors:{group}"]
            for label in labels:
                ratio = contrast(colors["BackgroundNormal"], colors["Foreground" + label])
                if ratio < 4.5:
                    yield f"{seed} {mode} {group} {label}: {ratio:.2f}:1"


seeds = ("#6750a4", "#000000", "#ffffff", "#ff0000", "#00ff00", "#0000ff", "#ffff00", "#00ffff")
failures = [failure for seed in seeds for failure in check(seed)]
if failures:
    sys.exit("\n".join(failures))
