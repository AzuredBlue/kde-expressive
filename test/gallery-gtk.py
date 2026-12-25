#!/usr/bin/env python3
"""Shows common GTK controls. Usage: gallery-gtk.py 3|4   (4 uses libadwaita)"""
import sys

import gi

V = sys.argv[1]
gi.require_version("Gtk", V + ".0")
if V == "4":
    gi.require_version("Adw", "1")
    from gi.repository import Adw
from gi.repository import Gtk


def add(box, *children):
    for c in children:
        box.append(c) if V == "4" else box.pack_start(c, False, False, 0)
    return box


def row(*children):
    return add(Gtk.Box(spacing=10), *children)


def button(label, *classes, enabled=True):
    b = Gtk.Button(label=label, sensitive=enabled, focus_on_click=False)
    for c in classes:
        b.get_style_context().add_class(c)
    return b


def check(cls, label, active=True, group=None):
    w = cls(label=label)
    if group:
        w.set_group(group) if V == "4" else w.join_group(group)
    w.set_active(active)
    return w


def scale(value):
    s = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    s.set_value(value)
    s.set_draw_value(False)
    s.set_size_request(240, -1)
    return s


def build(app):
    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
    for side in ("top", "bottom", "start", "end"):
        getattr(page, "set_margin_" + side)(20)

    linked = Gtk.Box()
    linked.get_style_context().add_class("linked")
    add(linked, button("Left"), button("Mid"), button("Right"))
    toggle = Gtk.ToggleButton(label="Checked", active=True)
    add(page, row(button("Button"), button("Suggested", "suggested-action"), button("Delete", "destructive-action"),
                  toggle, button("Flat", "flat"), button("Disabled", enabled=False), linked))

    spin = Gtk.SpinButton.new_with_range(0, 100, 1)
    spin.set_value(42)
    combo = Gtk.DropDown.new_from_strings(["Drop-down"]) if V == "4" else Gtk.ComboBoxText()
    if V == "3":
        combo.append_text("Drop-down")
        combo.set_active(0)
    add(page, row(Gtk.Entry(text="Text field"), Gtk.Entry(placeholder_text="Placeholder"), spin, combo))

    radio = Gtk.CheckButton if V == "4" else Gtk.RadioButton
    on = check(radio, "On")
    switch = Gtk.Switch(active=True, valign=Gtk.Align.CENTER)
    off = Gtk.Switch(valign=Gtk.Align.CENTER)
    add(page, row(check(Gtk.CheckButton, "Checked"), check(Gtk.CheckButton, "Unchecked", False), on,
                  check(radio, "Off", False, on), switch, off))

    bar = Gtk.ProgressBar(fraction=0.6, valign=Gtk.Align.CENTER)
    bar.set_size_request(240, -1)
    add(page, row(scale(60), bar))

    listbox = Gtk.ListBox()
    for text in ("Normal row", "Selected row", "Another row"):
        label = Gtk.Label(label=text, xalign=0, margin_top=8, margin_bottom=8, margin_start=12)
        listbox.append(label) if V == "4" else listbox.add(label)
    listbox.select_row(listbox.get_row_at_index(1))
    add(page, listbox)

    win = Gtk.ApplicationWindow(application=app, title=f"GTK {V}", default_width=820, default_height=460)
    header = Gtk.HeaderBar()
    if V == "3":
        header.set_show_close_button(True)
        header.set_title("GTK 3")
    header.pack_start(button("Open"))
    header.pack_start(Gtk.ToggleButton(label="Toggled", active=True))
    header.pack_end(button("Save", "suggested-action"))
    win.set_titlebar(header)
    if V == "4":
        group = Adw.PreferencesGroup(title="libadwaita group")
        group.add(Adw.SwitchRow(title="Switch row", active=True))
        group.add(Adw.EntryRow(title="Entry row"))
        page.append(group)
        win.set_child(page)
        win.present()
    else:
        win.add(page)
        win.show_all()


app = (Adw.Application if V == "4" else Gtk.Application)(application_id="org.example.ExpressiveGallery")
app.connect("activate", build)
app.run()
