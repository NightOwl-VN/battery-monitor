"""
Configuration manager for Battery Monitor application.
Persists user settings such as selected devices, device preferences, autostart, and preferences.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List, Set


CONFIG_DIR = Path.home() / ".config" / "monitor_device_battery"
CONFIG_FILE = CONFIG_DIR / "config.json"


DEFAULT_CONFIG: Dict[str, Any] = {
    "auto_select_new": True,
    "device_preferences": {},  # {device_id: bool (is_selected)}
    "selected_device_ids": [],
    "known_device_ids": [],
    "update_interval_sec": 15,
    "show_laptop_battery": False,
    "icon_style": "system",  # "system" (large, matching Ubuntu system icons), "percent_badge", "stacked"
    "demo_mode": False,
    "language": "en"  # "en" (default) or "vi"
}


class ConfigManager:
    """Manages persistent application configuration."""

    def __init__(self, config_path: Path = CONFIG_FILE):
        self.config_path = config_path
        self.data: Dict[str, Any] = dict(DEFAULT_CONFIG)
        self.load()

    def load(self) -> None:
        """Load configuration from disk, creating defaults if not found."""
        if not self.config_path.exists():
            self.save()
            return

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, dict):
                    self.data.update(loaded)
                    # Never persist demo mode across sessions unless explicitly requested via CLI
                    self.data["demo_mode"] = False
                    # Ensure device_preferences dictionary exists and purge legacy demo entries
                    if "device_preferences" not in self.data or not isinstance(self.data["device_preferences"], dict):
                        self.data["device_preferences"] = {}
                        for d_id in self.data.get("selected_device_ids", []):
                            if not str(d_id).startswith("demo_"):
                                self.data["device_preferences"][d_id] = True
                    else:
                        self.data["device_preferences"] = {
                            k: v for k, v in self.data["device_preferences"].items() if not str(k).startswith("demo_")
                        }
                    if "selected_device_ids" in self.data and isinstance(self.data["selected_device_ids"], list):
                        self.data["selected_device_ids"] = [
                            k for k in self.data["selected_device_ids"] if not str(k).startswith("demo_")
                        ]
                    if "known_device_ids" in self.data and isinstance(self.data["known_device_ids"], list):
                        self.data["known_device_ids"] = [
                            k for k in self.data["known_device_ids"] if not str(k).startswith("demo_")
                        ]
        except Exception as e:
            print(f"[ConfigManager] Error loading config: {e}. Using defaults.")

    def save(self) -> None:
        """Save current configuration to disk."""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            save_data = dict(self.data)
            # Never persist demo_mode=True to disk
            save_data["demo_mode"] = False
            if "device_preferences" in save_data and isinstance(save_data["device_preferences"], dict):
                save_data["device_preferences"] = {
                    k: v for k, v in save_data["device_preferences"].items() if not str(k).startswith("demo_")
                }
            if "selected_device_ids" in save_data and isinstance(save_data["selected_device_ids"], list):
                save_data["selected_device_ids"] = [
                    k for k in save_data["selected_device_ids"] if not str(k).startswith("demo_")
                ]
            if "known_device_ids" in save_data and isinstance(save_data["known_device_ids"], list):
                save_data["known_device_ids"] = [
                    k for k in save_data["known_device_ids"] if not str(k).startswith("demo_")
                ]
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[ConfigManager] Error saving config: {e}")

    @property
    def auto_select_new(self) -> bool:
        return bool(self.data.get("auto_select_new", True))

    @auto_select_new.setter
    def auto_select_new(self, value: bool) -> None:
        self.data["auto_select_new"] = bool(value)
        self.save()

    @property
    def device_preferences(self) -> Dict[str, bool]:
        prefs = self.data.get("device_preferences", {})
        if not isinstance(prefs, dict):
            prefs = {}
            self.data["device_preferences"] = prefs
        return prefs

    def get_device_selection(self, device_id: str) -> bool:
        """
        Get display selection state for a device.
        If previously saved, restores saved preference.
        If new device, applies auto_select_new and remembers choice.
        """
        prefs = self.device_preferences
        if device_id in prefs:
            return bool(prefs[device_id])

        # New device: apply auto_select_new default
        default_val = self.auto_select_new
        self.set_device_preference(device_id, default_val)
        return default_val

    def set_device_preference(self, device_id: str, is_selected: bool) -> None:
        """Save user's display preference for a device (persists across disconnects/reconnects)."""
        prefs = self.device_preferences
        prefs[device_id] = bool(is_selected)
        self.data["device_preferences"] = prefs

        # Also sync to selected_device_ids set
        current_selected = self.selected_device_ids
        if is_selected:
            current_selected.add(device_id)
        else:
            current_selected.discard(device_id)
        self.data["selected_device_ids"] = list(current_selected)
        self.save()

    @property
    def selected_device_ids(self) -> Set[str]:
        return set(self.data.get("selected_device_ids", []))

    @selected_device_ids.setter
    def selected_device_ids(self, ids: Set[str]) -> None:
        self.data["selected_device_ids"] = list(ids)
        self.save()

    def is_device_selected(self, device_id: str) -> bool:
        """Check if a specific device is selected for display on taskbar."""
        return self.get_device_selection(device_id)

    def set_device_selected(self, device_id: str, selected: bool) -> None:
        """Add or remove a device from the taskbar display selection."""
        self.set_device_preference(device_id, selected)

    @property
    def known_device_ids(self) -> Set[str]:
        return set(self.data.get("known_device_ids", []))

    def mark_device_known(self, device_id: str) -> None:
        """Mark a device ID as previously seen."""
        known = self.known_device_ids
        known.add(device_id)
        self.data["known_device_ids"] = list(known)
        self.save()

    @property
    def update_interval_sec(self) -> int:
        return int(self.data.get("update_interval_sec", 15))

    @update_interval_sec.setter
    def update_interval_sec(self, sec: int) -> None:
        self.data["update_interval_sec"] = max(5, int(sec))
        self.save()

    @property
    def show_laptop_battery(self) -> bool:
        return bool(self.data.get("show_laptop_battery", False))

    @show_laptop_battery.setter
    def show_laptop_battery(self, val: bool) -> None:
        self.data["show_laptop_battery"] = bool(val)
        self.save()

    @property
    def demo_mode(self) -> bool:
        return bool(self.data.get("demo_mode", False))

    @demo_mode.setter
    def demo_mode(self, val: bool) -> None:
        self.data["demo_mode"] = bool(val)
        self.save()

    @property
    def icon_style(self) -> str:
        # Default to "square" so icons fill the panel without being shrunk
        return str(self.data.get("icon_style", "square"))

    @icon_style.setter
    def icon_style(self, style: str) -> None:
        self.data["icon_style"] = style
        self.save()

    @property
    def language(self) -> str:
        """Current display language: 'en' (default) or 'vi'."""
        lang = str(self.data.get("language", "en"))
        return lang if lang in ("en", "vi") else "en"

    @language.setter
    def language(self, lang: str) -> None:
        self.data["language"] = lang if lang in ("en", "vi") else "en"
        self.save()
