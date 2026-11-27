"""
Autostart manager for Ubuntu / Linux desktop environments.
Manages ~/.config/autostart/battery-monitor.desktop to enable or disable
starting the application upon user login.
"""

import os
import sys
from pathlib import Path
from typing import Optional, Union


class AutostartManager:
    """Handles enabling and disabling application autostart."""

    AUTOSTART_DIR = Path.home() / ".config" / "autostart"
    DESKTOP_FILE_NAME = "battery-monitor.desktop"

    def __init__(self, app_entry_script: Optional[Union[str, Path]] = None):
        if app_entry_script is None:
            # Default to app.py in project root
            base_dir = Path(__file__).resolve().parent.parent
            self.app_entry_script = base_dir / "app.py"
        else:
            self.app_entry_script = Path(app_entry_script).resolve()

        self.desktop_file_path = self.AUTOSTART_DIR / self.DESKTOP_FILE_NAME

    def is_autostart_enabled(self) -> bool:
        """Check if autostart desktop file exists and is active."""
        if not self.desktop_file_path.exists():
            return False

        try:
            with open(self.desktop_file_path, "r", encoding="utf-8") as f:
                content = f.read()
                # Check for explicit disabling
                if "X-GNOME-Autostart-enabled=false" in content:
                    return False
                return True
        except Exception as e:
            print(f"[AutostartManager] Error reading autostart file: {e}")
            return False

    def set_autostart(self, enabled: bool) -> bool:
        """Enable or disable autostart by writing or removing the desktop entry."""
        try:
            if enabled:
                self.AUTOSTART_DIR.mkdir(parents=True, exist_ok=True)
                python_bin = sys.executable or "/usr/bin/python3"
                exec_cmd = f"{python_bin} {self.app_entry_script} --minimized"

                content = (
                    "[Desktop Entry]\n"
                    "Type=Application\n"
                    "Name=Battery Monitor\n"
                    "Comment=Display battery percentage of connected devices on taskbar\n"
                    f"Exec={exec_cmd}\n"
                    "Terminal=false\n"
                    "Categories=Utility;HardwareSettings;\n"
                    "X-GNOME-Autostart-enabled=true\n"
                    "StartupNotify=false\n"
                )

                with open(self.desktop_file_path, "w", encoding="utf-8") as f:
                    f.write(content)
                os.chmod(self.desktop_file_path, 0o755)
                return True
            else:
                if self.desktop_file_path.exists():
                    self.desktop_file_path.unlink()
                return True
        except Exception as e:
            print(f"[AutostartManager] Error changing autostart state: {e}")
            return False


# For typing fallback
Optional_path = Path
