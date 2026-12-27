"""Supply Qt stylesheets for widgets Union cannot address by name."""
import os
import re
import shutil
import sys
from pathlib import Path


def install(data, app):
    name = f"org.kde.{app}.desktop"
    source = next((Path(base) / "applications" / name
                   for base in os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":")
                   if base and (Path(base) / "applications" / name).is_file()), None)
    if not source:
        return
    target = data / "applications" / name
    saved = data / "kde-expressive" / name
    if target.is_symlink() or (target.exists() and (not saved.exists() or target.read_bytes() != saved.read_bytes())):
        print(f"Keeping your custom {app} launcher.")
        return

    # Only extend the stock command. Keep URL arguments, translations and shortcuts.
    original = source.read_text()
    sheet = data / "kde-expressive" / f"{app}.qss"
    if any(c in str(sheet) for c in '\\\"$`\n'):
        return
    argument = str(sheet).replace("%", "%%")
    updated, count = re.subn(rf"^Exec={app}(?= |$)", f'Exec={app} -stylesheet "{argument}"', original,
                             count=1, flags=re.MULTILINE)
    if count:
        target.parent.mkdir(parents=True, exist_ok=True)
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(__file__).with_name(sheet.name), sheet)
        saved.write_text(updated)
        target.write_text(updated)


if __name__ == "__main__":
    for app in ("dolphin", "kcalc"):
        install(Path(sys.argv[1]), app)
