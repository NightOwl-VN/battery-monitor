"""
Tray indicator manager for Ubuntu Taskbar.
Uses native Ayatana AppIndicator (via libayatana-appindicator3) to display
full-sized device icons WITH percentage text labels ('85%') right beside the icon.
Seamlessly hides (PASSIVE) and shows (ACTIVE) without recreating C indicators on toggle.
Falls back to QSystemTrayIcon if Ayatana AppIndicator is unavailable.
"""

import os
import ctypes
from pathlib import Path
from typing import Dict, List, Set, Optional

from PyQt5.QtCore import QObject, pyqtSignal, QTimer
from PyQt5.QtWidgets import QSystemTrayIcon, QMenu
from PyQt5.QtGui import QIcon

import gi
try:
    gi.require_version('GLib', '2.0')
    gi.require_version('Gtk', '3.0')
    from gi.repository import GLib, Gtk
    Gtk.init_check()
    # Mute libayatana-appindicator deprecation warning
    GLib.log_set_handler(
        'libayatana-appindicator',
        GLib.LogLevelFlags.LEVEL_WARNING | GLib.LogLevelFlags.LEVEL_MESSAGE | GLib.LogLevelFlags.LEVEL_INFO,
        lambda *args: None,
        None
    )
    GTK_AVAILABLE = True
except Exception:
    GTK_AVAILABLE = False

from .device import BatteryDevice
from .icon_generator import IconGenerator
from .autostart import AutostartManager
from .i18n import t


ICONS_CACHE_DIR = Path("/tmp/battery_monitor_icons")


class AyatanaDeviceIndicator:
    """Manages a single native Ayatana AppIndicator with an icon AND a text label."""

    def __init__(
        self,
        lib,
        device_id: str,
        on_show_window,
        on_refresh,
        on_toggle_autostart,
        on_quit,
        autostart_mgr: AutostartManager,
        lang: str = "en"
    ):
        self.lib = lib
        self.device_id = device_id
        self.on_show_window = on_show_window
        self.on_refresh = on_refresh
        self.on_toggle_autostart = on_toggle_autostart
        self.on_quit = on_quit
        self.autostart_mgr = autostart_mgr
        self.lang = lang

        self.indicator = None
        self.menu = None
        self.is_active = False
        self._last_device: Optional[BatteryDevice] = None

        ICONS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self._init_indicator()

    def _init_indicator(self) -> None:
        """Create Ayatana AppIndicator instance."""
        # Sanitize indicator id to prevent D-Bus naming errors
        clean_id = "".join(c if c.isalnum() else "_" for c in self.device_id)
        ind_id = f"battery_ind_{clean_id}".encode("utf-8")
        # Category: 1 = APPLICATION_STATUS
        self.indicator = self.lib.app_indicator_new(ind_id, b"battery", 1)
        self.lib.app_indicator_set_icon_theme_path(
            self.indicator,
            str(ICONS_CACHE_DIR).encode("utf-8")
        )

    def update(self, dev: BatteryDevice) -> None:
        """Update icon pixmap, percentage label, and context menu, making indicator ACTIVE."""
        self._last_device = dev
        # 1. Generate full-sized crisp icon (matching system icon size)
        pixmap = IconGenerator.create_tray_pixmap(dev, style="system", scale=2.0)
        clean_id = "".join(c if c.isalnum() else "_" for c in dev.id)
        icon_name = f"icon_{clean_id}"
        icon_path = ICONS_CACHE_DIR / f"{icon_name}.png"
        pixmap.save(str(icon_path))

        # Update indicator icon
        self.lib.app_indicator_set_icon_full(
            self.indicator,
            icon_name.encode("utf-8"),
            dev.name.encode("utf-8")
        )

        # 2. Update percentage label BESIDE the icon
        pct_label = f"{dev.percentage}%"
        if dev.is_charging:
            pct_label = f"⚡{dev.percentage}%"

        # Guide string "100%" reserves width so taskbar layout doesn't jitter
        self.lib.app_indicator_set_label(
            self.indicator,
            pct_label.encode("utf-8"),
            b"100%"
        )

        # 3. Update Gtk context menu
        self._build_menu(dev)

        # Set Status to ACTIVE (1)
        self.lib.app_indicator_set_status(self.indicator, 1)
        self.is_active = True

    def set_language(self, lang: str) -> None:
        """Update display language and rebuild context menu."""
        self.lang = lang
        if self._last_device:
            self._build_menu(self._last_device)

    def _build_menu(self, dev: BatteryDevice) -> None:
        """Build Gtk.Menu for this indicator."""
        menu = Gtk.Menu()

        dup_str = f" #{dev.duplicate_index}" if dev.duplicate_index else ""
        header_text = t(
            "tray_header",
            self.lang,
            name=dev.name,
            dup=dup_str,
            pct=dev.percentage,
            state=dev.get_battery_state_text(self.lang)
        )
        header_item = Gtk.MenuItem(label=header_text)
        header_item.set_sensitive(False)
        menu.append(header_item)

        menu.append(Gtk.SeparatorMenuItem())

        open_item = Gtk.MenuItem(label=t("tray_open", self.lang))
        open_item.connect("activate", lambda w: self.on_show_window())
        menu.append(open_item)

        refresh_item = Gtk.MenuItem(label=t("tray_refresh", self.lang))
        refresh_item.connect("activate", lambda w: self.on_refresh())
        menu.append(refresh_item)

        autostart_item = Gtk.CheckMenuItem(label=t("tray_autostart", self.lang))
        autostart_item.set_active(self.autostart_mgr.is_autostart_enabled())
        autostart_item.connect("toggled", lambda w: self.on_toggle_autostart(w.get_active()))
        menu.append(autostart_item)

        menu.append(Gtk.SeparatorMenuItem())

        quit_item = Gtk.MenuItem(label=t("tray_quit", self.lang))
        quit_item.connect("activate", lambda w: self.on_quit())
        menu.append(quit_item)

        menu.show_all()
        self.menu = menu

        # Attach to indicator
        self.lib.app_indicator_set_menu(self.indicator, hash(menu))

    def hide(self) -> None:
        """Hide indicator from taskbar by setting status to PASSIVE (0)."""
        if self.indicator and self.is_active:
            self.lib.app_indicator_set_status(self.indicator, 0)
            self.is_active = False


class TrayManager(QObject):
    """
    Manages system tray indicators on Ubuntu Taskbar.
    Uses Ayatana AppIndicator with text label beside the icon.
    Toggles between ACTIVE (visible) and PASSIVE (hidden) to prevent recreation errors.
    """

    request_toggle_window = pyqtSignal()
    request_show_window = pyqtSignal()
    request_refresh = pyqtSignal()
    request_quit = pyqtSignal()
    autostart_changed = pyqtSignal(bool)

    def __init__(self, autostart_mgr: AutostartManager, lang: str = "en", parent: Optional[QObject] = None):
        super().__init__(parent)
        self.autostart_mgr = autostart_mgr
        self.lang = lang

        # Attempt to load libayatana-appindicator
        self.lib_ayatana = self._load_ayatana()
        self.use_ayatana = (self.lib_ayatana is not None and GTK_AVAILABLE)

        # Persistent indicators cache: {device_id: AyatanaDeviceIndicator or QSystemTrayIcon}
        self.indicators: Dict[str, Any] = {}

        # Standby indicator
        self.standby_indicator = None
        self._init_standby()

        # Timer to pump Gtk event loop if Ayatana is used
        if self.use_ayatana:
            self.gtk_timer = QTimer(self)
            self.gtk_timer.timeout.connect(self._pump_gtk_events)
            self.gtk_timer.start(50)

    def _load_ayatana(self):
        """Load libayatana-appindicator3 library via ctypes."""
        for lib_name in ["libayatana-appindicator3.so.1", "libappindicator3.so.1"]:
            try:
                lib = ctypes.CDLL(lib_name)
                lib.app_indicator_new.restype = ctypes.c_void_p
                lib.app_indicator_new.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]
                lib.app_indicator_set_status.argtypes = [ctypes.c_void_p, ctypes.c_int]
                lib.app_indicator_set_label.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
                lib.app_indicator_set_icon_theme_path.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
                lib.app_indicator_set_icon_full.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
                lib.app_indicator_set_menu.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
                return lib
            except Exception:
                continue
        return None

    def _pump_gtk_events(self) -> None:
        """Pump Gtk events for menu clicks and signals."""
        if GTK_AVAILABLE:
            while Gtk.events_pending():
                Gtk.main_iteration_do(False)

    def _init_standby(self) -> None:
        """Create standby indicator shown when no devices are active."""
        if self.use_ayatana:
            ICONS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            logo = IconGenerator.create_app_logo(48)
            logo_path = ICONS_CACHE_DIR / "battery_standby.png"
            logo.save(str(logo_path))

            self.standby_indicator = self.lib_ayatana.app_indicator_new(
                b"battery_monitor_standby",
                b"battery_standby",
                1
            )
            self.lib_ayatana.app_indicator_set_icon_theme_path(
                self.standby_indicator,
                str(ICONS_CACHE_DIR).encode("utf-8")
            )
            self.lib_ayatana.app_indicator_set_icon_full(
                self.standby_indicator,
                b"battery_standby",
                b"Battery Monitor"
            )

            menu = Gtk.Menu()
            title_item = Gtk.MenuItem(label="🔋 Battery Monitor")
            title_item.set_sensitive(False)
            menu.append(title_item)
            menu.append(Gtk.SeparatorMenuItem())

            open_item = Gtk.MenuItem(label=t("tray_open", self.lang))
            open_item.connect("activate", lambda w: self.request_show_window.emit())
            menu.append(open_item)

            refresh_item = Gtk.MenuItem(label=t("tray_refresh", self.lang))
            refresh_item.connect("activate", lambda w: self.request_refresh.emit())
            menu.append(refresh_item)

            autostart_item = Gtk.CheckMenuItem(label=t("tray_autostart", self.lang))
            autostart_item.set_active(self.autostart_mgr.is_autostart_enabled())
            autostart_item.connect("toggled", lambda w: self._on_toggle_autostart(w.get_active()))
            menu.append(autostart_item)

            menu.append(Gtk.SeparatorMenuItem())
            quit_item = Gtk.MenuItem(label=t("tray_quit", self.lang))
            quit_item.connect("activate", lambda w: self.request_quit.emit())
            menu.append(quit_item)

            menu.show_all()
            self.standby_menu = menu
            self.lib_ayatana.app_indicator_set_menu(self.standby_indicator, hash(menu))
            self.lib_ayatana.app_indicator_set_status(self.standby_indicator, 1)
        else:
            logo_pixmap = IconGenerator.create_app_logo(48)
            self.standby_indicator = QSystemTrayIcon(QIcon(logo_pixmap), self)
            self.standby_indicator.setToolTip("Battery Monitor\nChưa có thiết bị nào hiển thị")
            self.standby_indicator.activated.connect(lambda: self.request_show_window.emit())
            self.standby_indicator.show()

    def update_tray(
        self,
        all_devices: List[BatteryDevice],
        selected_ids: Set[str],
        icon_style: str = "system"
    ) -> None:
        """
        Update indicators to reflect currently selected devices.
        Seamlessly toggles status between ACTIVE (1) and PASSIVE (0) without object recreation.
        """
        active_selected: List[BatteryDevice] = [
            dev for dev in all_devices
            if dev.id in selected_ids and dev.connected
        ]

        self._calculate_duplicates(active_selected)
        active_ids = {dev.id for dev in active_selected}

        # 1. Hide indicators that are no longer selected (do NOT delete, preserve for reuse!)
        for dev_id, ind in self.indicators.items():
            if dev_id not in active_ids:
                ind.hide()

        # 2. Add or re-activate indicators for currently selected devices
        for dev in active_selected:
            if self.use_ayatana:
                ind = self.indicators.get(dev.id)
                if not ind:
                    ind = AyatanaDeviceIndicator(
                        lib=self.lib_ayatana,
                        device_id=dev.id,
                        on_show_window=self.request_show_window.emit,
                        on_refresh=self.request_refresh.emit,
                        on_toggle_autostart=self._on_toggle_autostart,
                        on_quit=self.request_quit.emit,
                        autostart_mgr=self.autostart_mgr,
                        lang=self.lang
                    )
                    self.indicators[dev.id] = ind
                # Re-activate and update icon + percentage label
                ind.update(dev)
            else:
                # Qt fallback
                tray_icon = self.indicators.get(dev.id)
                if not tray_icon:
                    tray_icon = QSystemTrayIcon(self)
                    tray_icon.activated.connect(lambda: self.request_toggle_window.emit())
                    self.indicators[dev.id] = tray_icon

                qicon = IconGenerator.create_tray_icon(dev, style="system")
                tray_icon.setIcon(qicon)
                tooltip = f"{dev.name}: {dev.percentage}% ({dev.battery_state_text})"
                tray_icon.setToolTip(tooltip)
                if not tray_icon.isVisible():
                    tray_icon.show()

        # 3. Handle standby indicator visibility
        has_active = any(
            getattr(ind, "is_active", False) if self.use_ayatana else ind.isVisible()
            for ind in self.indicators.values()
        )

        if not has_active:
            if self.use_ayatana:
                self.lib_ayatana.app_indicator_set_status(self.standby_indicator, 1)
            else:
                if not self.standby_indicator.isVisible():
                    self.standby_indicator.show()
        else:
            if self.use_ayatana:
                self.lib_ayatana.app_indicator_set_status(self.standby_indicator, 0)
            else:
                if self.standby_indicator.isVisible():
                    self.standby_indicator.hide()

    def _on_toggle_autostart(self, enabled: bool) -> None:
        """Handle autostart toggle from context menu."""
        self.autostart_mgr.set_autostart(enabled)
        self.autostart_changed.emit(enabled)

    def _calculate_duplicates(self, devices: List[BatteryDevice]) -> None:
        """Assign duplicate indices to devices sharing the same type."""
        groups: Dict[str, List[BatteryDevice]] = {}
        for dev in devices:
            groups.setdefault(dev.device_type, []).append(dev)

        for dev_type, group in groups.items():
            if len(group) > 1:
                sorted_group = sorted(group, key=lambda d: (d.name, d.id))
                for idx, dev in enumerate(sorted_group, start=1):
                    dev.duplicate_index = idx
            else:
                for dev in group:
                    dev.duplicate_index = None

    def set_language(self, lang: str) -> None:
        """Update language across all indicators and menus."""
        self.lang = lang
        for ind in self.indicators.values():
            if hasattr(ind, "set_language"):
                ind.set_language(lang)

    def cleanup(self) -> None:
        """Cleanup all indicators before application exit."""
        for ind in self.indicators.values():
            ind.hide()
        self.indicators.clear()

        if self.standby_indicator:
            if self.use_ayatana:
                self.lib_ayatana.app_indicator_set_status(self.standby_indicator, 0)
            else:
                self.standby_indicator.hide()


# Typing fallback
Any = object
