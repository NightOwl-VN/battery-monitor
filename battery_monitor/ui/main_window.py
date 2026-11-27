"""
Modern dashboard window for Battery Monitor.
Features:
- Frameless dark window with rounded corners (bo góc)
- Compact top controls pulling the device list up for maximized visibility
- Intuitive drag-to-move custom title bar
- Live battery status and automatic reconnection configuration preservation
"""

from datetime import datetime
from typing import Dict, List, Set, Optional

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QSizePolicy, QGraphicsDropShadowEffect
)
from PyQt5.QtGui import QIcon, QPixmap, QColor
from PyQt5.QtCore import Qt, QPoint, QTimer, pyqtSlot

from ..config import ConfigManager
from ..device import BatteryDevice
from ..detector import DeviceDetector
from ..icon_generator import IconGenerator
from ..tray_manager import TrayManager
from ..autostart import AutostartManager
from ..i18n import t
from .styles import MAIN_STYLESHEET, rem_to_px
from .toggle_switch import AnimatedToggle
from .device_card import DeviceCard


class DraggableTitleBar(QFrame):
    """Custom title bar supporting smooth window dragging across all non-button regions."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._drag_pos: Optional[QPoint] = None

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            top_win = self.window()
            handle = top_win.windowHandle()
            if handle is not None and hasattr(handle, "startSystemMove"):
                try:
                    if handle.startSystemMove():
                        event.accept()
                        return
                except Exception:
                    pass
            self._drag_pos = event.globalPos() - top_win.frameGeometry().topLeft()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() == Qt.LeftButton and self._drag_pos is not None:
            top_win = self.window()
            top_win.move(event.globalPos() - self._drag_pos)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        self._drag_pos = None
        super().mouseReleaseEvent(event)


class MainWindow(QMainWindow):
    """Main application window with custom dark rounded frame and compact layout."""

    def __init__(
        self,
        config_mgr: ConfigManager,
        detector: DeviceDetector,
        tray_mgr: TrayManager,
        autostart_mgr: AutostartManager,
        parent=None
    ):
        super().__init__(parent)
        self.config_mgr = config_mgr
        self.detector = detector
        self.tray_mgr = tray_mgr
        self.autostart_mgr = autostart_mgr
        self.lang = self.config_mgr.language
        self.tray_mgr.set_language(self.lang)

        # Cached device list
        self.devices: List[BatteryDevice] = []
        self.device_cards: Dict[str, DeviceCard] = {}
        self._empty_widget: Optional[QFrame] = None
        self._drag_pos: Optional[QPoint] = None

        self._setup_window_properties()
        self._init_ui()
        self._connect_signals()

        # Initial scan and UI refresh
        self.refresh_devices()

    def _setup_window_properties(self) -> None:
        """Configure dark frameless window with rounded corners and compact 2/3 dimensions."""
        self.setWindowTitle(t("app_title", self.lang))
        self.resize(640, 530)
        self.setMinimumSize(540, 440)

        # Enable frameless window with transparent root background for rounded corners
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        # Set window icon
        logo = IconGenerator.create_app_logo(64)
        self.setWindowIcon(QIcon(logo))

        # Apply dark modern stylesheet
        self.setStyleSheet(MAIN_STYLESHEET)

    def _init_ui(self) -> None:
        """Build generous window layout with maximized device list area."""
        central = QWidget(self)
        central.setObjectName("CentralContainer")
        central.setAttribute(Qt.WA_StyledBackground, True)
        self.setCentralWidget(central)

        # Main wrapper layout with padding for shadow
        outer_layout = QVBoxLayout(central)
        outer_layout.setContentsMargins(12, 12, 12, 12)

        # Root dark frame with rounded corners
        self.window_root = QFrame(central)
        self.window_root.setObjectName("WindowRoot")
        self.window_root.setAttribute(Qt.WA_StyledBackground, True)

        # Subtle drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 4)
        self.window_root.setGraphicsEffect(shadow)

        root_layout = QVBoxLayout(self.window_root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # 1. Custom Title Bar (Dark & Draggable, compact 38px)
        title_bar = DraggableTitleBar(self.window_root)
        title_bar.setObjectName("CustomTitleBar")
        title_bar.setAttribute(Qt.WA_StyledBackground, True)
        title_bar.setFixedHeight(38)
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(12, 0, 8, 0)
        tb_layout.setSpacing(8)

        # App icon + Title (transparent for mouse events so dragging works on entire bar)
        logo_label = QLabel(title_bar)
        logo_label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        logo_label.setPixmap(IconGenerator.create_app_logo(22))
        tb_layout.addWidget(logo_label)

        title_label = QLabel(t("app_title", self.lang), title_bar)
        title_label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        title_label.setObjectName("WindowTitle")
        self.title_label = title_label
        tb_layout.addWidget(title_label)

        tb_layout.addStretch()

        # Window Action Buttons
        self.btn_lang = QPushButton(t("language_btn", self.lang), title_bar)
        self.btn_lang.setObjectName("LangBtn")
        self.btn_lang.setToolTip(t("language_tooltip", self.lang))
        self.btn_lang.setCursor(Qt.PointingHandCursor)
        self.btn_lang.clicked.connect(self._on_toggle_language)
        tb_layout.addWidget(self.btn_lang)

        self.btn_refresh = QPushButton("↻", title_bar)
        self.btn_refresh.setObjectName("RefreshSmallBtn")
        self.btn_refresh.setToolTip(t("refresh_tooltip", self.lang))
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.refresh_devices)
        tb_layout.addWidget(self.btn_refresh)

        btn_min = QPushButton("—", title_bar)
        btn_min.setProperty("class", "TitleBarBtn")
        btn_min.setToolTip(t("minimize_tooltip", self.lang))
        btn_min.setCursor(Qt.PointingHandCursor)
        btn_min.clicked.connect(self.hide)
        self.btn_min = btn_min
        tb_layout.addWidget(btn_min)

        btn_close = QPushButton("✕", title_bar)
        btn_close.setProperty("class", "TitleBarBtn")
        btn_close.setObjectName("CloseBtn")
        btn_close.setToolTip(t("close_tooltip", self.lang))
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self._on_close_clicked)
        self.btn_close = btn_close
        tb_layout.addWidget(btn_close)

        root_layout.addWidget(title_bar)

        # 2. Main Content Container
        content_container = QWidget(self.window_root)
        c_layout = QVBoxLayout(content_container)
        c_layout.setContentsMargins(12, 10, 12, 8)
        c_layout.setSpacing(8)

        # Compact Controls Toolbar
        toolbar = QFrame(content_container)
        toolbar.setObjectName("CompactToolbar")
        toolbar.setAttribute(Qt.WA_StyledBackground, True)
        tb_sub_layout = QHBoxLayout(toolbar)
        tb_sub_layout.setContentsMargins(10, 6, 10, 6)
        tb_sub_layout.setSpacing(12)

        # Quick stats chip
        self.stat_chip = QLabel(t("stats_chip", self.lang, connected=0, taskbar=0), toolbar)
        self.stat_chip.setProperty("class", "StatChip")
        tb_sub_layout.addWidget(self.stat_chip)

        tb_sub_layout.addStretch()

        # Compact Autostart Toggle (compact 40px switch)
        lbl_auto_boot = QLabel(t("autostart_label", self.lang), toolbar)
        lbl_auto_boot.setProperty("class", "ToolLabel")
        self.lbl_auto_boot = lbl_auto_boot
        tb_sub_layout.addWidget(lbl_auto_boot)

        self.toggle_autostart = AnimatedToggle(toolbar, track_radius=10.0, thumb_radius=8.0)
        self.toggle_autostart.setChecked(self.autostart_mgr.is_autostart_enabled())
        self.toggle_autostart.setToolTip(t("autostart_tooltip", self.lang))
        self.toggle_autostart.toggled.connect(self._on_autostart_toggled)
        tb_sub_layout.addWidget(self.toggle_autostart)

        # Compact Auto-select Toggle (compact 40px switch)
        lbl_auto_sel = QLabel(t("autoselect_label", self.lang), toolbar)
        lbl_auto_sel.setProperty("class", "ToolLabel")
        self.lbl_auto_sel = lbl_auto_sel
        tb_sub_layout.addWidget(lbl_auto_sel)

        self.toggle_autoselect = AnimatedToggle(toolbar, track_radius=10.0, thumb_radius=8.0)
        self.toggle_autoselect.setChecked(self.config_mgr.auto_select_new)
        self.toggle_autoselect.setToolTip(t("autoselect_tooltip", self.lang))
        self.toggle_autoselect.toggled.connect(self._on_autoselect_toggled)
        tb_sub_layout.addWidget(self.toggle_autoselect)

        c_layout.addWidget(toolbar)

        # Section Header (Pulled up high)
        sec_header = QHBoxLayout()
        sec_header.setContentsMargins(2, 4, 2, 2)
        lbl_title = QLabel(t("section_title", self.lang), content_container)
        lbl_title.setProperty("class", "SectionHeader")
        self.lbl_section_title = lbl_title
        sec_header.addWidget(lbl_title)
        sec_header.addStretch()

        hint = QLabel(t("section_hint", self.lang), content_container)
        hint.setStyleSheet(rem_to_px("color: #6c7086; font-size: 0.75rem; background: transparent;"))
        self.lbl_section_hint = hint
        sec_header.addWidget(hint)
        c_layout.addLayout(sec_header)

        # 3. Expanded Scroll Area for Device Cards (Takes max space)
        self.scroll_area = QScrollArea(content_container)
        self.scroll_area.setAttribute(Qt.WA_StyledBackground, True)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("background-color: #12121e; border: none;")

        viewport = self.scroll_area.viewport()
        viewport.setAttribute(Qt.WA_StyledBackground, True)
        viewport.setStyleSheet("background-color: #12121e; border: none;")

        self.cards_container = QWidget()
        self.cards_container.setObjectName("CardsContainer")
        self.cards_container.setAttribute(Qt.WA_StyledBackground, True)
        self.cards_container.setStyleSheet("background-color: #12121e; border: none;")

        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(8)
        self.cards_layout.addStretch()

        self.scroll_area.setWidget(self.cards_container)
        c_layout.addWidget(self.scroll_area, stretch=1)

        root_layout.addWidget(content_container, stretch=1)

        # 4. Toast / Status Notification Bar at bottom (compact 30px)
        self.toast_banner = QFrame(self.window_root)
        self.toast_banner.setObjectName("ToastBanner")
        self.toast_banner.setAttribute(Qt.WA_StyledBackground, True)
        self.toast_banner.setFixedHeight(30)
        t_layout = QHBoxLayout(self.toast_banner)
        t_layout.setContentsMargins(12, 0, 12, 0)
        self.toast_text = QLabel("Đang sẵn sàng.", self.toast_banner)
        self.toast_text.setObjectName("ToastText")
        t_layout.addWidget(self.toast_text)
        t_layout.addStretch()

        self.lbl_last_update = QLabel("", self.toast_banner)
        self.lbl_last_update.setStyleSheet(rem_to_px("color: #6c7086; font-size: 0.70rem; background: transparent;"))
        t_layout.addWidget(self.lbl_last_update)

        root_layout.addWidget(self.toast_banner)

        outer_layout.addWidget(self.window_root)

    # Window drag events for frameless title bar
    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and event.pos().y() <= 60:
            handle = self.windowHandle()
            if handle is not None and hasattr(handle, "startSystemMove"):
                try:
                    if handle.startSystemMove():
                        event.accept()
                        return
                except Exception:
                    pass
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() == Qt.LeftButton and self._drag_pos is not None:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        self._drag_pos = None

    def _connect_signals(self) -> None:
        """Connect UI and Tray Manager signals."""
        self.tray_mgr.request_show_window.connect(self._show_and_raise)
        self.tray_mgr.request_toggle_window.connect(self._toggle_window_visibility)
        self.tray_mgr.request_refresh.connect(self.refresh_devices)
        self.tray_mgr.autostart_changed.connect(self._sync_autostart_ui)

        # Real-time DBus signal listener for instant connect / disconnect / reconnect
        self._dbus_debounce_timer = QTimer(self)
        self._dbus_debounce_timer.setSingleShot(True)
        self._dbus_debounce_timer.setInterval(300)
        self._dbus_debounce_timer.timeout.connect(self.refresh_devices)
        self.detector.setup_change_listener(self._on_device_dbus_signal)

    def _on_device_dbus_signal(self) -> None:
        """Triggered in real-time when UPower or BlueZ emits device state changes."""
        if hasattr(self, "_dbus_debounce_timer"):
            self._dbus_debounce_timer.start()

    @pyqtSlot()
    def refresh_devices(self) -> None:
        """
        Scan for actively connected devices.
        Automatically restores previous user configurations when devices reconnect.
        """
        include_internal = self.config_mgr.show_laptop_battery

        # Detect only currently connected devices
        self.devices = self.detector.detect_devices(include_internal=include_internal)

        # Restore user configuration for each connected device
        selected_ids: Set[str] = set()
        for dev in self.devices:
            is_selected = self.config_mgr.get_device_selection(dev.id)
            if is_selected:
                selected_ids.add(dev.id)

        # Assign duplicate indices for active devices
        DeviceDetector.assign_duplicate_indices(self.devices)

        # Update Device Cards UI
        self._populate_device_cards()

        # Update Taskbar Tray indicators
        self.tray_mgr.update_tray(
            all_devices=self.devices,
            selected_ids=selected_ids,
            icon_style=self.config_mgr.icon_style
        )

        # Update quick stats chip
        active_count = len(self.devices)
        disp_count = len(selected_ids)
        self.stat_chip.setText(t("stats_chip", self.lang, connected=active_count, taskbar=disp_count))

        now_str = datetime.now().strftime("%H:%M:%S")
        self.lbl_last_update.setText(t("last_update", self.lang, time=now_str))
        self.show_toast(t("toast_updated", self.lang, connected=active_count, taskbar=disp_count))

    def _clear_cards_layout(self) -> None:
        """Remove all child widgets and spacers from cards layout."""
        while self.cards_layout.count() > 0:
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def _populate_device_cards(self) -> None:
        """
        Reconcile device cards efficiently in-place.
        Avoids destroying and recreating widgets to eliminate switch animations and UI flickering.
        """
        current_ids = [dev.id for dev in self.devices]

        if not self.devices:
            if self._empty_widget is not None and not self.device_cards:
                return

            self._clear_cards_layout()
            self.device_cards.clear()

            self.cards_layout.addStretch(1)

            empty_widget = QFrame(self)
            empty_widget.setObjectName("EmptyWidget")
            empty_widget.setAttribute(Qt.WA_StyledBackground, True)
            empty_widget.setMaximumWidth(460)
            empty_widget.setStyleSheet(rem_to_px("""
                QFrame#EmptyWidget {
                    background-color: #161624;
                    border: 1px dashed #2a2a3c;
                    border-radius: 12px;
                }
                QFrame#EmptyWidget QLabel {
                    border: none;
                    background: transparent;
                    background-color: transparent;
                    padding: 0px;
                    margin: 0px;
                }
            """))
            e_layout = QVBoxLayout(empty_widget)
            e_layout.setContentsMargins(20, 24, 20, 24)
            e_layout.setAlignment(Qt.AlignCenter)
            e_layout.setSpacing(10)

            icon_lbl = QLabel(empty_widget)
            icon_lbl.setPixmap(IconGenerator.create_device_icon_pixmap("other", 42, fg_color=QColor("#6c7086")))
            icon_lbl.setAlignment(Qt.AlignCenter)
            e_layout.addWidget(icon_lbl)

            msg_title = QLabel(t("empty_title", self.lang), empty_widget)
            msg_title.setWordWrap(True)
            msg_title.setStyleSheet(rem_to_px("""
                color: #cdd6f4;
                font-size: 0.95rem;
                font-weight: bold;
                background: transparent;
                border: none;
            """))
            msg_title.setAlignment(Qt.AlignCenter)
            e_layout.addWidget(msg_title)
            self._msg_empty_title = msg_title

            msg_sub = QLabel(t("empty_desc", self.lang), empty_widget)
            msg_sub.setWordWrap(True)
            msg_sub.setStyleSheet(rem_to_px("""
                color: #6c7086;
                font-size: 0.75rem;
                background: transparent;
                border: none;
            """))
            msg_sub.setAlignment(Qt.AlignCenter)
            e_layout.addWidget(msg_sub)
            self._msg_empty_desc = msg_sub

            self.cards_layout.addWidget(empty_widget, 0, Qt.AlignCenter)
            self.cards_layout.addStretch(1)
            self._empty_widget = empty_widget
            return

        # If empty widget was previously shown, remove it
        if self._empty_widget is not None:
            self._clear_cards_layout()
            self.device_cards.clear()
            self._empty_widget = None

        # 1. Remove disconnected devices
        for old_id in list(self.device_cards.keys()):
            if old_id not in current_ids:
                old_card = self.device_cards.pop(old_id)
                self.cards_layout.removeWidget(old_card)
                old_card.deleteLater()

        # 2. Update existing cards or create new ones
        for dev in self.devices:
            is_sel = self.config_mgr.get_device_selection(dev.id)
            if dev.id in self.device_cards:
                # In-place update: zero flickering, zero switch re-animation
                self.device_cards[dev.id].update_device(dev, is_sel)
            else:
                card = DeviceCard(device=dev, is_selected=is_sel, lang=self.lang, parent=self.cards_container)
                card.display_toggled.connect(self._on_card_display_toggled)
                self.device_cards[dev.id] = card
                # Insert before bottom stretch
                count = self.cards_layout.count()
                if count > 0 and self.cards_layout.itemAt(count - 1).spacerItem() is not None:
                    self.cards_layout.insertWidget(count - 1, card)
                else:
                    self.cards_layout.addWidget(card)

        # 3. Ensure trailing stretch exists so cards stay top-aligned
        count = self.cards_layout.count()
        if count == 0 or self.cards_layout.itemAt(count - 1).spacerItem() is None:
            self.cards_layout.addStretch(1)

    def _update_language_ui(self) -> None:
        """Dynamically update all UI labels and tooltips to the current language."""
        lang = self.lang
        self.setWindowTitle(t("app_title", lang))
        self.title_label.setText(t("app_title", lang))
        self.btn_lang.setText(t("language_btn", lang))
        self.btn_lang.setToolTip(t("language_tooltip", lang))
        self.btn_refresh.setToolTip(t("refresh_tooltip", lang))
        self.btn_min.setToolTip(t("minimize_tooltip", lang))
        self.btn_close.setToolTip(t("close_tooltip", lang))

        self.lbl_auto_boot.setText(t("autostart_label", lang))
        self.toggle_autostart.setToolTip(t("autostart_tooltip", lang))
        self.lbl_auto_sel.setText(t("autoselect_label", lang))
        self.toggle_autoselect.setToolTip(t("autoselect_tooltip", lang))

        self.lbl_section_title.setText(t("section_title", lang))
        self.lbl_section_hint.setText(t("section_hint", lang))

        disp_count = sum(1 for d in self.devices if self.config_mgr.get_device_selection(d.id))
        self.stat_chip.setText(t("stats_chip", lang, connected=len(self.devices), taskbar=disp_count))

        # Update each card
        for card in self.device_cards.values():
            card.set_language(lang)

        # Update empty state labels if currently visible
        if getattr(self, "_empty_widget", None) is not None:
            if hasattr(self, "_msg_empty_title"):
                self._msg_empty_title.setText(t("empty_title", lang))
            if hasattr(self, "_msg_empty_desc"):
                self._msg_empty_desc.setText(t("empty_desc", lang))

    def _on_toggle_language(self) -> None:
        """Fast one-click switch between English and Vietnamese."""
        new_lang = "vi" if self.lang == "en" else "en"
        self.lang = new_lang
        self.config_mgr.language = new_lang
        self.tray_mgr.set_language(new_lang)
        self._update_language_ui()
        self.show_toast(t("toast_lang_changed", new_lang))

    def _on_card_display_toggled(self, device_id: str, is_selected: bool) -> None:
        """Handle user toggling a device card switch."""
        self.config_mgr.set_device_preference(device_id, is_selected)

        # Refresh tray indicators seamlessly without recreation error
        self.tray_mgr.update_tray(
            all_devices=self.devices,
            selected_ids=self.config_mgr.selected_device_ids,
            icon_style=self.config_mgr.icon_style
        )

        disp_count = sum(1 for d in self.devices if self.config_mgr.get_device_selection(d.id))
        self.stat_chip.setText(t("stats_chip", self.lang, connected=len(self.devices), taskbar=disp_count))

        dev_name = next((d.name for d in self.devices if d.id == device_id), device_id)
        if is_selected:
            self.show_toast(t("toast_device_enabled", self.lang, name=dev_name))
        else:
            self.show_toast(t("toast_device_hidden", self.lang, name=dev_name))

    def _on_autoselect_toggled(self, checked: bool) -> None:
        """Handle change in auto-select preference."""
        self.config_mgr.auto_select_new = checked
        status = t("toast_autoselect_on", self.lang) if checked else t("toast_autoselect_off", self.lang)
        self.show_toast(status)

    def _on_autostart_toggled(self, checked: bool) -> None:
        """Handle autostart switch."""
        success = self.autostart_mgr.set_autostart(checked)
        if success:
            msg = t("toast_autostart_on", self.lang) if checked else t("toast_autostart_off", self.lang)
            self.show_toast(msg)
        else:
            self.show_toast(t("toast_autostart_error", self.lang))

    def _sync_autostart_ui(self, enabled: bool) -> None:
        """Sync UI toggle if autostart was changed via context menu."""
        self.toggle_autostart.blockSignals(True)
        self.toggle_autostart.setChecked(enabled)
        self.toggle_autostart.blockSignals(False)

    def show_toast(self, message: str) -> None:
        """Show non-blocking in-app notification message."""
        self.toast_text.setText(message)

    def _show_and_raise(self) -> None:
        """Show window and bring to front."""
        self.show()
        self.setWindowState(self.windowState() & ~Qt.WindowMinimized | Qt.WindowActive)
        self.raise_()
        self.activateWindow()

    def _toggle_window_visibility(self) -> None:
        """Toggle showing or hiding the window."""
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self._show_and_raise()

    def _on_close_clicked(self) -> None:
        """Handle close button click by hiding to tray with notification."""
        self.hide()
        self.show_toast(t("toast_minimized", self.lang))

    def closeEvent(self, event) -> None:
        """Intercept close button to minimize to taskbar tray instead of quitting."""
        event.ignore()
        self.hide()
        self.show_toast(t("toast_minimized", self.lang))
