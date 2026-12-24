# Tonal

A compact **Material 3 Expressive** theme for KDE Plasma that takes its colors from your wallpaper.

![Green and pink wallpapers, dark and light](previews/pink-green.png)

- **One look everywhere:** KDE and GTK apps, titlebars, the panel and its pop-ups, Kate and Konsole
- **Follows your wallpaper:** change the picture and the colors change with it
- **Google's own colors:** the palette comes from Material's 2025 Expressive rules
- **Dark and light**

## Install

You need Plasma 6.8 with Union, plus `matugen` and Node.js. GTK apps also need `adw-gtk3`. On Arch:

```sh
sudo pacman -S --needed union aurorae matugen nodejs adw-gtk-theme
```

Then clone it somewhere it can stay, because it runs from that folder:

```sh
git clone https://github.com/AzuredBlue/tonal.git
cd tonal
./install.sh        # or: ./install.sh light
```

That's all. Tonal is now on, and it updates its colors on every wallpaper change, also after a restart.

| To | Run |
|---|---|
| Update | `git pull && ./install.sh` |
| Switch to light or dark | `./install.sh light` or `./install.sh dark` |
| Pause the wallpaper colors | `systemctl --user disable --now tonal.path` |
| Remove it and go back to Breeze | `./uninstall.sh` |

If you move the folder, run `./install.sh` again.

## What changes when

| Right away | After reopening the app |
|---|---|
| KDE apps, titlebars, panel | GTK apps, code colors in Kate, the terminal |

Tonal follows the wallpaper of the main screen, and only while its own color scheme is active.

## Your own color

```sh
./tonal --color '#6750a4' --gtk --apply
./tonal --image picture.jpg --mode light --gtk --apply
```

Pause the wallpaper colors first, or the next wallpaper replaces yours.
`--type` picks another Material scheme, such as `tonal-spot` or `vibrant`.

## Known limits

- Controls do not animate, because Union has no transitions yet.
- The theme color follows the wallpaper's overall tone. A pink rose on a grey background can give violet.
- Apps with their own color scheme still get a titlebar in the system's colors.
- Windows that draw their own titlebar keep it.

## Changing it

| File | What it holds |
|---|---|
| `style/contents/css/` | KDE apps. Sizes and strengths are in `tokens.css` |
| `plasma_theme.py` | panel, pop-ups and their controls |
| `decoration/` | titlebar |
| `gtk/` | GTK apps |
| `syntax_theme.py` | Kate and Konsole colors |
| `material/` | Google's color library, in one file |

`test/render.sh out/` draws every control in dark and light without touching your desktop.
After a change, run `./install.sh`. For the titlebar, choose Breeze under Window Decorations first, because KWin remembers the old files.

## License

BSD-2-Clause. Google's color library in `material/` is Apache-2.0.
