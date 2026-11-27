"""
Data model and helper functions for battery-powered devices.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BatteryDevice:
    """Represents a connected device with battery information."""
    id: str  # Unique persistent identifier (native path, MAC, or UPower path)
    name: str  # Display name (e.g. "MX Master 4")
    device_type: str  # 'mouse', 'keyboard', 'headphones', 'speaker', 'gamepad', 'pen', 'touchpad', 'battery', 'phone', 'other'
    percentage: int  # 0 to 100
    is_charging: bool = False
    state: str = "unknown"  # "charging", "discharging", "full", "empty", "unknown"
    model: str = ""
    vendor: str = ""
    serial: str = ""
    native_path: str = ""
    is_internal_battery: bool = False
    connected: bool = True
    duplicate_index: Optional[int] = None  # 1, 2, 3 if multiple of same type
    is_demo: bool = False

    def get_type_display_name(self, lang: str = "en") -> str:
        """Human-readable name for device type in the specified language."""
        from .i18n import t
        key = f"type_{self.device_type}"
        res = t(key, lang)
        return res if res != key else t("type_other", lang)

    @property
    def type_display_name(self) -> str:
        """Type display name in default language."""
        return self.get_type_display_name("en")

    @property
    def duplicate_label(self) -> str:
        """Label showing duplicate index if applicable, e.g. '#1', '#2'."""
        if self.duplicate_index is not None:
            return f"#{self.duplicate_index}"
        return ""

    @property
    def full_display_name(self) -> str:
        """Full name including duplicate index if present."""
        if self.duplicate_index is not None:
            return f"{self.name} #{self.duplicate_index}"
        return self.name

    @property
    def battery_status_color(self) -> str:
        """Hex color code reflecting battery state and level."""
        if self.is_charging:
            return "#06b6d4"  # Cyan when charging
        if self.percentage >= 50:
            return "#10b981"  # Emerald green
        if self.percentage >= 20:
            return "#f59e0b"  # Amber yellow
        return "#ef4444"      # Crimson red for low battery

    def get_battery_state_text(self, lang: str = "en") -> str:
        """Friendly state description in the specified language."""
        from .i18n import t
        if self.is_charging:
            return t("state_charging", lang)
        if self.state == "full" or self.percentage == 100:
            return t("state_full", lang)
        if self.state == "discharging":
            return t("state_in_use", lang)
        return t("state_connected", lang)

    @property
    def battery_state_text(self) -> str:
        """Friendly state description in default language."""
        return self.get_battery_state_text("en")
