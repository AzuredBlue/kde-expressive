"""Draws the KDE Expressive desktop theme for the Plasma panel, pop-ups, tooltips and their controls.

Shapes are colored through KDE's ColorScheme classes, so they follow the active color scheme.
Anything not drawn here falls back to Plasma's default theme.
"""
import json
import math

SIDES = ("top", "bottom", "left", "right")
CLASSES = ("Background", "Text", "Highlight")
# Plasma grows hover and focus frames by their margins, or by their corners if they have none.
OVERLAY = 0.001


class Svg:
    """Collects nine-slice frames. Plasma finds the parts by id, so their position is irrelevant."""

    def __init__(self):
        self.parts = []
        self.y = 0

    def _path(self, name, d, x, y, attributes):
        self.parts.append(f'<path id="{name}" transform="translate({x} {y})" d="{d}" {attributes}/>')

    def frame(self, prefix, radius, color, opacity=1.0, margin=None, solid=False, gap=0, flat_right=False, pad=0):
        """A filled rounded rectangle. Opacity 0 keeps the frame but draws nothing visible.

        A solid frame is painted on the background color, so that its corners can overlap when Plasma draws it very small.
        A gap keeps the shape that far away from the left and right ends.
        Padding keeps the shape that far away from all four edges.
        A flat right end is 1 px wide, so that it cannot cover the round left corners of a very short frame.
        """
        p = f"{prefix}-" if prefix else ""
        r, c = radius, 8
        look = f'class="ColorScheme-{color}" style="fill:currentColor;fill-opacity:{opacity}"'
        far = r + c
        pieces = {
            "topleft": (0, 0, f"M{r} 0V{r}H0A{r} {r} 0 0 1 {r} 0Z"), "topright": (far, 0, f"M0 0V{r}H{r}A{r} {r} 0 0 0 0 0Z"),
            "bottomleft": (0, far, f"M{r} {r}V0H0A{r} {r} 0 0 0 {r} {r}Z"), "bottomright": (far, far, f"M0 {r}V0H{r}A{r} {r} 0 0 1 0 {r}Z"),
            "top": (r, 0, f"M0 0H{c}V{r}H0Z"), "bottom": (r, far, f"M0 0H{c}V{r}H0Z"),
            "left": (0, r, f"M0 0H{r}V{c}H0Z"), "right": (far, r, f"M0 0H{r}V{c}H0Z"), "center": (r, r, f"M0 0H{c}V{c}H0Z"),
        }
        if flat_right:
            for name, high in (("topright", r), ("right", c), ("bottomright", r)):
                pieces[name] = (*pieces[name][:2], f"M0 0H1V{high}H0Z")
        for name, (x, y, d) in pieces.items():
            if pad and name != "center":
                wide = r + pad if "left" in name or "right" in name else c
                high = r + pad if "top" in name or "bottom" in name else c
                left, top = pad if "left" in name else 0, pad if "top" in name else 0
                self.parts.append(f'<g id="{p + name}" transform="translate({x + pad - left} {y + pad - top + self.y})">'
                                  f'<path d="M0 0H{wide}V{high}H0Z" style="fill:#000;fill-opacity:0"/>'
                                  f'<path d="{d}" transform="translate({left} {top})" {look}/></g>')
            elif gap and name != "center" and name not in ("top", "bottom"):
                left = "left" in name
                high = c if name in ("left", "right") else r
                self.parts.append(f'<g id="{p + name}" transform="translate({x if left else x + gap} {y + self.y})">'
                                  f'<path d="M0 0H{r + gap}V{high}H0Z" style="fill:#000;fill-opacity:0"/>'
                                  f'<path d="{d}" transform="translate({gap if left else 0} 0)" {look}/></g>')
            elif solid:
                self.parts.append(f'<g id="{p + name}" transform="translate({x} {y + self.y})">'
                                  f'<path d="{d}" class="ColorScheme-Background" style="fill:currentColor"/><path d="{d}" {look}/></g>')
            else:
                self._path(p + name, d, x + pad, y + pad + self.y, look)
        if margin is not None:
            self.hints(p + "hint", "margin", margin)
        self.y += 2 * (r + pad) + c + 4

    def ring(self, prefix, radius, color, width=2):
        """A focus outline: the frame's edge without its inside."""
        r, w, c, i = radius, width, 8, radius - width
        look = f'class="ColorScheme-{color}" style="fill:currentColor"'
        far = r + c
        pieces = {
            "topleft": (0, 0, r, r, f"M{r} 0A{r} {r} 0 0 0 0 {r}H{w}A{i} {i} 0 0 1 {r} {w}Z"),
            "topright": (far, 0, r, r, f"M0 0A{r} {r} 0 0 1 {r} {r}H{i}A{i} {i} 0 0 0 0 {w}Z"),
            "bottomleft": (0, far, r, r, f"M0 0A{r} {r} 0 0 0 {r} {r}V{i}A{i} {i} 0 0 1 {w} 0Z"),
            "bottomright": (far, far, r, r, f"M{r} 0A{r} {r} 0 0 1 0 {r}V{i}A{i} {i} 0 0 0 {i} 0Z"),
            "top": (r, 0, c, r, f"M0 0H{c}V{w}H0Z"), "bottom": (r, far, c, r, f"M0 {i}H{c}V{r}H0Z"),
            "left": (0, r, r, c, f"M0 0H{w}V{c}H0Z"), "right": (far, r, r, c, f"M{i} 0H{r}V{c}H{i}Z"),
            "center": (r, r, c, c, "M0 0"),
        }
        for name, (x, y, wide, high, d) in pieces.items():
            # The invisible box gives every piece its full size.
            self.parts.append(f'<g id="{prefix}-{name}" transform="translate({x} {y + self.y})">'
                              f'<path d="M0 0H{wide}V{high}H0Z" style="fill:#000;fill-opacity:0"/><path d="{d}" {look}/></g>')
        self.hints(f"{prefix}-hint", "margin", OVERLAY)
        self.y += 2 * r + c + 4

    def edge_line(self, prefix, edge, color, margin, gap=0):
        """A 3 px line with round ends along one edge of an invisible frame. A gap shortens it on the left and right."""
        round_ = {"left": "M3 0V3H1.5A1.5 1.5 0 0 1 1.5 0Z", "right": "M0 0V3H1.5A1.5 1.5 0 0 0 1.5 0Z",
                  "top": "M0 3V1.5A1.5 1.5 0 0 1 3 1.5V3Z", "bottom": "M0 0V1.5A1.5 1.5 0 0 0 3 1.5V0Z"}
        ends = ("left", "right") if edge in ("top", "bottom") else ("top", "bottom")
        drawn = {edge: "M0 0H8V3H0Z" if ends[0] == "left" else "M0 0H3V8H0Z"}
        for end in ends:
            drawn[edge + end if ends[0] == "left" else end + edge] = round_[end]
        for row, (y, high) in {"top": (0, 3), "": (3, 8), "bottom": (11, 3)}.items():
            for column, (x, wide) in {"left": (0, gap + 3), "": (gap + 3, 8), "right": (gap + 11, gap + 3)}.items():
                name = row + column or "center"
                self.parts.append(f'<g id="{prefix}-{name}" transform="translate({x} {y + self.y})">'
                                  f'<path d="M0 0H{wide}V{high}H0Z" style="fill:#000;fill-opacity:0"/>'
                                  f'<path d="{drawn.get(name, "M0 0")}" transform="translate({gap if column == "left" else 0} 0)" class="ColorScheme-{color}" style="fill:currentColor"/></g>')
        self.hints(f"{prefix}-hint", "margin", margin)
        self.y += 18

    def hints(self, prefix, kind, size):
        """One size, or a (vertical, horizontal) pair."""
        for i, side in enumerate(SIDES):
            size_ = size[i // 2] if isinstance(size, tuple) else size
            self._path(f"{prefix}-{side}-{kind}", f"M0 0H{size_}V{size_}H0Z", 60 + i * 20, self.y, 'style="fill:#f0f"')

    def part(self, name, width, height, box, color, opacity=1.0):
        """A single rounded shape, centered in an invisible box that sets its size."""
        x, y, r = (box[0] - width) / 2, (box[1] - height) / 2, min(width, height) / 2
        self.parts.append(f'<g id="{name}" transform="translate(60 {self.y})">'
                          f'<path d="M0 0H{box[0]}V{box[1]}H0Z" style="fill:#000;fill-opacity:0"/>'
                          f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{r}" '
                          f'class="ColorScheme-{color}" style="fill:currentColor;fill-opacity:{opacity}"/></g>')
        self.y += box[1] + 4

    def shadow(self, radius, size=14, strength=0.28):
        """A soft shadow around a frame with the given corner radius."""
        s, k, c = size, size + radius, 8
        stops = "".join(
            f'<stop offset="{{}}" stop-color="#000" stop-opacity="{strength * (1 - t) ** 2:.3f}"/>' for t in (0, .25, .5, .75, 1))
        radial = stops.format(*((radius + s * t) / k for t in (0, .25, .5, .75, 1)))
        linear = stops.format(0, .25, .5, .75, 1)
        y = self.y
        spots = {"topleft": (0, 0, k, k), "topright": (k + c, 0, 0, k), "bottomleft": (0, k + c, k, 0), "bottomright": (k + c, k + c, 0, 0)}
        for name, (x, dy, cx, cy) in spots.items():
            self.parts.append(f'<radialGradient id="g-{name}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{k}">{radial}</radialGradient>')
            # Only the ring outside the frame's corner, so nothing darkens the frame itself.
            sx, sy = (1 if cx == 0 else -1), (1 if cy == 0 else -1)
            sweep = 1 if sx * sy > 0 else 0
            ring = (f"M{cx + sx * radius} {cy}H{cx + sx * k}V{cy + sy * k}H{cx}V{cy + sy * radius}"
                    f"A{radius} {radius} 0 0 {1 - sweep} {cx + sx * radius} {cy}Z")
            self._path(f"shadow-{name}", ring, x, y + dy, f'style="fill:url(#g-{name})"')
        lines = {"top": (k, 0, c, s, 0, s, 0, 0), "bottom": (k, k + c + radius, c, s, 0, 0, 0, s),
                 "left": (0, k, s, c, s, 0, 0, 0), "right": (k + c + radius, k, s, c, 0, 0, s, 0)}
        for name, (x, dy, w, h, x1, y1, x2, y2) in lines.items():
            self.parts.append(f'<linearGradient id="g-{name}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{linear}</linearGradient>')
            self._path(f"shadow-{name}", f"M0 0H{w}V{h}H0Z", x, y + dy, f'style="fill:url(#g-{name})"')
        self._path("shadow-center", f"M0 0H{c}V{c}H0Z", k, y + k, 'style="fill:#000;fill-opacity:0"')
        self.y += 2 * k + c + 4
        self.hints("shadow-hint", "margin", s)
        self.y += s + 4

    def render(self):
        css = "".join(f".ColorScheme-{name}{{color:#888}}" for name in CLASSES)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="{self.y}">'
                f'<defs><style type="text/css" id="current-color-scheme">{css}</style></defs>\n'
                + "\n".join(self.parts) + "\n</svg>\n")


def cookie(size, bumps, depth):
    """Material's scalloped circle, as path data."""
    points = []
    for i in range(bumps * 16):
        angle = 2 * math.pi * i / (bumps * 16)
        radius = size / 2 * (1 - depth + depth * abs(math.cos(bumps * angle / 2)))
        points.append(f"{size / 2 + radius * math.sin(angle):.2f} {size / 2 - radius * math.cos(angle):.2f}")
    return "M" + "L".join(points) + "Z"


def splash_path():
    """Six petals with an off-centre aperture for the splash screen."""
    points = []
    for i in range(120):
        angle = math.tau * i / 120
        radius = 20 + 3.5 * math.cos(6 * angle)
        points.append(f"{24 + radius * math.sin(angle):.2f} {24 - radius * math.cos(angle):.2f}")
    return "M" + "L".join(points) + "ZM24 12a8 8 0 1 0 0 16a8 8 0 1 0 0 -16Z"


def window_shadow():
    """The picture that the title bar's BorderImage stretches around windows."""
    svg = Svg()
    svg.shadow(20, size=40, strength=0.4)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">{"".join(svg.parts)}</svg>\n'


def surface(radius, margin, thick=None, shadow=True, tint=0):
    svg = Svg()
    if tint:
        svg.frame("", radius, "Highlight", tint, margin=margin, solid=True)
    else:
        svg.frame("", radius, "Background", margin=margin)
    svg.frame("mask", radius, "Background")
    svg.hints("hint", "inset", OVERLAY)  # lets the content of tray pop-ups reach the edge
    svg.y += 4
    if thick:
        svg.part("thick-center", 8, 8, (8, 8), "Background")  # without it Plasma ignores the margins
        svg.hints("thick-hint", "margin", thick)
        svg.y += thick + 4
    if shadow:
        svg.shadow(radius)
    return svg.render()


def view_item():
    svg = Svg()
    # Keep the contour still as the launcher moves from hover to selection.
    for state, strength in (("normal", 0), ("hover", 0.19), ("selected", 0.30), ("selected+hover", 0.38)):
        svg.frame(state, 12, "Highlight", strength, margin=(6, 12))
    return svg.render()


def list_item():
    svg = Svg()
    svg.frame("normal", 12, "Text", 0, margin=(6, 12))
    svg.frame("hover", 12, "Highlight", 0.12, margin=(6, 12))
    svg.frame("pressed", 12, "Highlight", 0.24, margin=(6, 12))
    svg.frame("section", 8, "Text", 0.05, margin=(6, 12))
    return svg.render()


def button():
    svg = Svg()
    svg.frame("normal", 14, "Highlight", 0.3, margin=(6, 10), solid=True)  # also the box of check boxes
    # Notifications put these in the very corner of the pop-up. The padding keeps them inside its round corner.
    # Radius and padding together stay within 14, half of the smallest button, so that the corners do not overlap.
    for prefix, radius, opacity, pad in (("toolbutton-hover", 9, 0.12, 5), ("toolbutton-pressed", 8, 0.24, 6)):
        svg.frame(prefix, radius, "Highlight", opacity, margin=(6, 10), pad=pad)
    # Solid and stronger than the normal shape, which Plasma leaves visible below it.
    svg.frame("pressed", 8, "Highlight", 0.45, margin=(6, 10), solid=True)
    svg.frame("hover", 14, "Highlight", 0.12, margin=OVERLAY)
    svg.ring("focus", 14, "Highlight")
    svg.ring("toolbutton-focus", 14, "Highlight")
    return svg.render()


def line_edit():
    svg = Svg()
    svg.frame("base", 14, "Highlight", 0.09, margin=(6, 12))
    svg.frame("hover", 14, "Highlight", 0.04, margin=OVERLAY)
    svg.edge_line("focus", "bottom", "Highlight", margin=OVERLAY, gap=11)
    return svg.render()


def progress_bar():
    """The Plasma meter shared by the volume and brightness OSDs and panel widgets."""
    svg = Svg()
    look = 'class="ColorScheme-Highlight" style="fill:currentColor;fill-opacity:{}"'
    start, middle = "M8 4A8 8 0 0 0 8 20Z", "M0 4H8V20H0Z"
    handle = "M4 2A2 2 0 0 1 8 2V22A2 2 0 0 1 4 22Z"
    parts = {"bar-inactive-left": (8, start, 0.26), "bar-inactive-center": (8, middle, 0.26),
             "bar-inactive-right": (10, "M0 4H2A8 8 0 0 1 2 20H0Z", 0.26),
             "bar-active-left": (8, start, 1), "bar-active-center": (8, middle, 1), "bar-active-right": (12, handle, 1)}
    for name, (width, d, opacity) in parts.items():
        # The gaps beside the handle hide the track with the background color.
        gap = '<path d="M0 4H12V20H0Z" class="ColorScheme-Background" style="fill:currentColor"/>' if name == "bar-active-right" else ""
        # A stop dot stays visible until the handle reaches the end.
        stop = '<circle cx="3" cy="12" r="2.5" class="ColorScheme-Highlight" style="fill:currentColor"/>' if name == "bar-inactive-right" else ""
        svg.parts.append(f'<g id="{name}" transform="translate(0 {svg.y})"><path d="M0 0H{width}V24H0Z" style="fill:#000;fill-opacity:0"/>'
                         f'{gap}<path d="{d}" {look.format(opacity)}/>{stop}</g>')
        svg.y += 28
    svg.hints("bar-active-hint", "margin", 4)  # Plasma hides a bar shorter than its margins, where the handle would stick out
    svg._path("hint-bar-size", "M0 0H24V24H0Z", 80, 30, 'style="fill:#f0f"')
    return svg.render()


def checkmarks():
    svg = Svg()
    svg.parts.append('<g id="checkbox"><rect width="16" height="16" rx="3" class="ColorScheme-Highlight" style="fill:currentColor"/>'
                     '<path d="M4 8.5L7 11.5L12.5 5" class="ColorScheme-Background" '
                     'style="fill:none;stroke:currentColor;stroke-width:2"/></g>')
    svg.y = 20
    svg.part("radiobutton", 8, 8, (16, 16), "Highlight")
    return svg.render()


def radio_button():
    svg = Svg()
    svg.part("hint-size", 16, 16, (16, 16), "Text", 0)
    svg.part("shadow", 16, 16, (16, 16), "Text", 0)
    for name, color, opacity in (("normal", "Text", 0.7), ("checked", "Highlight", 1), ("hover", "Highlight", 1), ("focus", "Highlight", 1)):
        svg.parts.append(f'<g id="{name}" transform="translate(0 {svg.y})"><path d="M0 0H16V16H0Z" style="fill:#000;fill-opacity:0"/>'
                         f'<circle cx="8" cy="8" r="7" class="ColorScheme-{color}" '
                         f'style="fill:none;stroke:currentColor;stroke-width:2;stroke-opacity:{opacity}"/></g>')
        svg.y += 20
    svg.part("symbol", 8, 8, (16, 16), "Highlight")
    return svg.render()


def switch():
    svg = Svg()
    svg.frame("inactive", 13, "Highlight", 0.22)
    svg.frame("active", 13, "Highlight")
    svg.part("hint-bar-size", 44, 26, (44, 26), "Text", 0)
    svg.part("handle", 14, 14, (26, 26), "Text")
    svg.part("handle-hover", 20, 20, (26, 26), "Background")
    # Plasma uses one pressed thumb for both tracks. A rim keeps it visible on the pale track.
    check = ('<path d="M8 13l3.5 3.5L18 10" class="ColorScheme-Highlight" fill="none" '
             'style="stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round"/>')
    rim = '<circle cx="13" cy="13" r="10" class="ColorScheme-Text" fill="none" style="stroke:currentColor;stroke-width:2"/>'
    for name, detail in (("handle-active", check), ("handle-pressed", rim)):
        svg.parts.append(f'<g id="{name}" transform="translate(60 {svg.y})">'
                         '<path d="M0 0H26V26H0Z" style="fill:#000;fill-opacity:0"/>'
                         '<circle cx="13" cy="13" r="10" class="ColorScheme-Background" style="fill:currentColor"/>'
                         f'{detail}</g>')
        svg.y += 30
    svg.part("handle-focus", 26, 26, (26, 26), "Text", 0.3)
    return svg.render()


def slider():
    svg = Svg()
    svg.frame("groove", 7, "Highlight", 0.3, margin=7)
    # At 0 the fill stays inside the gap. Its flat end is under the handle, and Plasma's volume meter gets as short as 8 px.
    svg.frame("groove-highlight", 7, "Highlight", margin=4, flat_right=True)
    svg.part("hint-handle-size", 4, 28, (4, 28), "Text", 0)
    for axis, turn in (("horizontal", 1), ("vertical", -1)):
        # The handle brings its own gap, in the background color.
        (w, h), (gap_w, gap_h), (bar_w, bar_h) = (size[::turn] for size in ((14, 28), (14, 14), (4, 28)))
        svg.parts.append(f'<g id="{axis}-slider-handle" transform="translate(60 {svg.y})"><path d="M0 0H{w}V{h}H0Z" style="fill:#000;fill-opacity:0"/>'
                         f'<rect x="{(w - gap_w) / 2}" y="{(h - gap_h) / 2}" width="{gap_w}" height="{gap_h}" class="ColorScheme-Background" style="fill:currentColor"/>'
                         f'<rect x="{(w - bar_w) / 2}" y="{(h - bar_h) / 2}" width="{bar_w}" height="{bar_h}" rx="2" class="ColorScheme-Highlight" style="fill:currentColor"/></g>')
        svg.y += h + 4
        for state, width, box, opacity in (("hover", 6, 6, 1), ("focus", 10, 10, 0.48)):
            svg.part(f"{axis}-slider-{state}", *(width, 28)[::turn], (box, 28)[::turn], "Highlight", opacity)
    return svg.render()


def scroll_bar():
    svg = Svg()
    for prefix, color, opacity in (("slider", "Highlight", 0.45), ("mouseover-slider", "Highlight", 1),
                                   ("background-vertical", "Text", 0), ("background-horizontal", "Text", 0)):
        # Keep the same total width when the thumb grows from 4 to 8 px.
        radius = 4 if prefix == "mouseover-slider" else 2
        svg.frame(prefix, radius, color, opacity)
        svg.hints(f"{prefix}-hint", "inset", 8 - radius)
        svg.y += 10
    svg.part("hint-scrollbar-size", 4, 4, (4, 4), "Text", 0)
    return svg.render()


def tab_bar():
    """A pill behind the tabs at the top of pop-ups, a rounded line for the others and for open pop-ups in the panel."""
    svg = Svg()
    svg.frame("north-active-tab", 14, "Highlight", 0.3, margin=(6, 10), gap=4)
    svg.edge_line("south-active-tab", "top", "Highlight", margin=(10, 6))
    svg.edge_line("east-active-tab", "left", "Highlight", margin=(6, 5))
    svg.edge_line("west-active-tab", "right", "Highlight", margin=(6, 5))
    return svg.render()


def line():
    svg = Svg()
    svg.part("horizontal-line", 40, 1, (40, 1), "Text", 0.1)
    svg.part("vertical-line", 1, 40, (1, 40), "Text", 0)  # it would box in the launcher's scroll bar
    return svg.render()


def write(folder):
    """Write the theme into a desktoptheme folder."""
    files = {
        "widgets/viewitem.svg": view_item(),
        "widgets/listitem.svg": list_item(),
        "widgets/button.svg": button(),
        "widgets/switch.svg": switch(),
        "widgets/checkmarks.svg": checkmarks(),
        "widgets/radiobutton.svg": radio_button(),
        "widgets/slider.svg": slider(),
        "widgets/line.svg": line(),
        "widgets/tabbar.svg": tab_bar(),
        "widgets/scrollbar.svg": scroll_bar(),
        "widgets/lineedit.svg": line_edit(),
        "widgets/bar_meter_horizontal.svg": progress_bar(),
        "widgets/background.svg": surface(20, 14),
    }
    # Plasma looks in these variants first, depending on blur and transparency settings.
    for variant in ("", "solid/", "opaque/", "translucent/"):
        files[variant + "widgets/panel-background.svg"] = surface(16, 4, thick=8)
        files[variant + "dialogs/background.svg"] = surface(28, 16, tint=0.055)
        files[variant + "widgets/tooltip.svg"] = surface(16, (6, 14))
    for name, content in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    # The surfaces are opaque: blurring behind them only leaves bright pixels around the corners.
    (folder / "plasmarc").write_text("[BlurBehindEffect]\nenabled=false\n")
    (folder / "metadata.json").write_text(json.dumps({
        "KPlugin": {"Id": "kde-expressive", "Name": "Expressive", "Description": "Compact Material 3 for the desktop.",
                    "Version": "0.2", "License": "BSD-2-Clause"},
        "X-Plasma-API": "5.0",
    }, indent=4) + "\n")
