"""Check the overlay in a temporary icon theme without changing the desktop."""
import os
import re
import runpy
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

with tempfile.TemporaryDirectory() as home:
    data = Path(home)
    base = data / "icons/Test"
    (base / "22").mkdir(parents=True)
    (base / "index.theme").write_text("[Icon Theme]\nDirectories=22\n[22]\nSize=22\n")
    inactive = base / "22/preferences-system-bluetooth-inactive-symbolic.svg"
    inactive.write_text("original")
    theme = data / "icons/kde-expressive"
    with patch.dict(os.environ, HOME=home, XDG_DATA_HOME=home, XDG_DATA_DIRS=home), patch("subprocess.run") as run:
        run.return_value.stdout = "Test"
        run.return_value.returncode = 0
        for part in ("interface", "folders"):
            sys.argv = ["icons.py", "Test", "--only", part]
            runpy.run_path(str(Path(__file__).resolve().parents[1] / "icons.py"), run_name="__main__")
            for folder in ("small", "places"):
                icons = theme / folder
                assert (icons / "preferences-system-network.svg").exists() == (part == "interface")
                assert (icons / "preferences-desktop-icons.svg").exists() == (part == "interface")
                assert (icons / "preferences-desktop-effects.svg").exists() == (part == "interface")
                assert (icons / "folder.svg").exists() == (part == "folders")
                assert (icons / "kate.svg").exists() == (part == "interface")
                assert (icons / "accessories-calculator.svg").exists() == (part == "interface")
                assert not (icons / "firefox.svg").exists()
                # AMDGPU TOP shares this name with Plasma System Monitor.
                assert not (icons / "utilities-system-monitor.svg").exists()
                assert (icons / "edit-copy.svg").exists() == (part == "interface")
                assert not (icons / "audio-volume-high.svg").exists()
                assert not (icons / "view-split-left-right.svg").exists()
                if part == "interface":
                    rename = (icons / "edit-rename.svg").read_text()
                    assert float(re.search(r"scale\(([0-9.]+)", rename)[1]) > 0.5
                    assert (icons / inactive.name).samefile(inactive)
                else:
                    assert not (icons / inactive.name).exists()
    assert inactive.read_text() == "original"
