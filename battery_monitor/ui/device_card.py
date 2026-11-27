"""
Device card component for displaying individual connected peripheral details.
Scaled to compact 2/3 proportion with clean vector icon, duplicate badge (#1, #2),
battery progress bar, and display toggle switch.
"""

from PyQt5.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QProgressBar, QWidget
)
from PyQt5.QtGui import QPixmap, QColor
from PyQt5.QtCore import Qt, pyqtSignal

from ..device import BatteryDevice
from ..icon_generator import IconGenerator
from ..i18n import t
from .toggle_switch import AnimatedToggle
from .styles import rem_to_px


class DeviceCard(QFrame):
    """Card widget representing a single connected device."""

    display_toggled = pyqtSignal(str, bool)

    def __init__(self, device: BatteryDevice, is_selected: bool = False, lang: str = "en", parent=None):
        super().__init__(parent)
        self.device = device
        self._is_selected = is_selected
        self.lang = lang

        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setProperty("class", "DeviceCard")
        clean_css_id = "".join(c if c.isalnum() else "_" for c in device.id)
        self.setObjectName(f"card_{clean_css_id}")

        card_qss = rem_to_px(f"""
            QFrame#card_{clean_css_id} {{
                background-color: #181827;
                border: 1px solid #28283e;
                border-radius: 10px;
            }}
            QFrame#card_{clean_css_id}:hover {{
                background-color: #1e1e32;
                border: 1px solid #3c3c5c;
            }}
            QFrame#card_{clean_css_id} QLabel {{
                background-color: transparent;
                background: transparent;
                border: none;
            }}
        """)
        self.setStyleSheet(card_qss)
        self._init_ui()

    def _init_ui(self) -> None:
        """Construct card layout and sub-widgets (scaled to 2/3)."""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 10, 12, 10)
        main_layout.setSpacing(12)
        main_layout.setAlignment(Qt.AlignVCenter)

        # 1. Left: Device icon with duplicate badge (42x42 box, 34px icon, centered)
        icon_box = QLabel(self)
        icon_box.setFixedSize(42, 42)
        icon_box.setAlignment(Qt.AlignCenter)
        icon_box.setStyleSheet("""
            background-color: #11111b;
            border: 1px solid #28283e;
            border-radius: 8px;
            padding: 0px;
            margin: 0px;
        """)

        pixmap = IconGenerator.create_device_icon_pixmap(
            device_type=self.device.device_type,
            size=34,
            duplicate_index=self.device.duplicate_index,
            fg_color=QColor("#cdd6f4")
        )
        icon_box.setPixmap(pixmap)
        main_layout.addWidget(icon_box, 0, Qt.AlignVCenter)

        # 2. Middle: Info and battery progress bar
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        info_layout.setAlignment(Qt.AlignVCenter)

        # Top line: Name + Type Badge + Duplicate Badge
        title_row = QHBoxLayout()
        title_row.setSpacing(8)

        self.name_label = QLabel(self.device.name, self)
        self.name_label.setProperty("class", "DeviceName")
        self.name_label.setAutoFillBackground(False)
        self.name_label.setStyleSheet(rem_to_px("""
            color: #ffffff;
            font-size: 0.95rem;
            font-weight: bold;
            background: transparent;
            background-color: transparent;
            border: none;
        """))
        title_row.addWidget(self.name_label)

        type_text = self.device.get_type_display_name(self.lang)
        self.type_badge = QLabel(type_text, self)
        self.type_badge.setProperty("class", "DeviceTypeBadge")
        self.type_badge.setStyleSheet(rem_to_px("""
            background-color: #232336;
            color: #cdd6f4;
            border: 1px solid #363750;
            font-size: 0.70rem;
            font-weight: bold;
            border-radius: 4px;
            padding: 2px 6px;
        """))
        title_row.addWidget(self.type_badge)

        if self.device.duplicate_index is not None:
            dup_badge = QLabel(f"#{self.device.duplicate_index}", self)
            dup_badge.setProperty("class", "DuplicateBadge")
            dup_badge.setStyleSheet(rem_to_px("""
                background-color: #6366f1;
                color: #ffffff;
                font-size: 0.70rem;
                font-weight: bold;
                border-radius: 8px;
                padding: 1px 6px;
            """))
            dup_tooltip = t(
                "duplicate_tooltip",
                self.lang,
                index=self.device.duplicate_index,
                type=type_text
            )
            dup_badge.setToolTip(dup_tooltip)
            title_row.addWidget(dup_badge)

        title_row.addStretch()
        info_layout.addLayout(title_row)

        # Sub line: Model / details & battery state
        state_text = self.device.get_battery_state_text(self.lang)
        model_name = self.device.model or type_text
        details_text = f"{model_name} • {state_text}"
        self.details_label = QLabel(details_text, self)
        self.details_label.setProperty("class", "DeviceDetails")
        self.details_label.setAutoFillBackground(False)
        self.details_label.setStyleSheet(rem_to_px("""
            color: #9399b2;
            font-size: 0.75rem;
            background: transparent;
            background-color: transparent;
            border: none;
        """))
        info_layout.addWidget(self.details_label)

        # Battery progress bar (compact 6px height)
        self.battery_bar = QProgressBar(self)
        self.battery_bar.setRange(0, 100)
        self.battery_bar.setValue(self.device.percentage)
        self.battery_bar.setTextVisible(False)
        self.battery_bar.setFixedHeight(6)

        color_hex = self.device.battery_status_color
        self.battery_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #222234;
                border: none;
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background-color: {color_hex};
                border-radius: 3px;
            }}
        """)
        info_layout.addWidget(self.battery_bar)

        main_layout.addLayout(info_layout, stretch=1)

        # 3. Right: Percentage display and toggle switch
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        right_layout.setSpacing(5)

        pct_text = f"{self.device.percentage}%"
        if self.device.is_charging:
            pct_text = f"⚡ {pct_text}"

        self.pct_label = QLabel(pct_text, self)
        self.pct_label.setProperty("class", "BatteryPercentText")
        self.pct_label.setAutoFillBackground(False)
        self.pct_label.setStyleSheet(rem_to_px(f"""
            color: {color_hex};
            font-size: 1.05rem;
            font-weight: bold;
            background: transparent;
            background-color: transparent;
            border: none;
        """))
        self.pct_label.setAlignment(Qt.AlignRight)
        right_layout.addWidget(self.pct_label)

        toggle_row = QHBoxLayout()
        toggle_row.setSpacing(8)
        toggle_row.setAlignment(Qt.AlignRight)

        self.toggle_label = QLabel(t("taskbar_toggle", self.lang), self)
        self.toggle_label.setProperty("class", "DeviceDetails")
        self.toggle_label.setAutoFillBackground(False)
        self.toggle_label.setStyleSheet(rem_to_px("""
            color: #9399b2;
            font-size: 0.75rem;
            font-weight: 500;
            background: transparent;
            background-color: transparent;
            border: none;
        """))
        toggle_row.addWidget(self.toggle_label)

        # Compact 40px x 20px AnimatedToggle (2/3 scale)
        self.toggle = AnimatedToggle(
            self,
            track_radius=10.0,
            thumb_radius=8.0
        )
        self.toggle.setChecked(self._is_selected)
        self.toggle.toggled.connect(self._on_toggled)
        toggle_row.addWidget(self.toggle)

        right_layout.addLayout(toggle_row)
        main_layout.addLayout(right_layout)

    def set_language(self, lang: str) -> None:
        """Update language of labels inside this card dynamically."""
        self.lang = lang
        type_text = self.device.get_type_display_name(lang)
        self.type_badge.setText(type_text)

        state_text = self.device.get_battery_state_text(lang)
        model_name = self.device.model or type_text
        self.details_label.setText(f"{model_name} • {state_text}")
        self.toggle_label.setText(t("taskbar_toggle", lang))

    def update_device(self, device: BatteryDevice, is_selected: bool) -> None:
        """Update existing card state without recreating widgets or re-triggering animations."""
        self.device = device
        self.set_selected(is_selected)

        # Update percentage text and charging icon
        pct_text = f"{device.percentage}%"
        if device.is_charging:
            pct_text = f"⚡ {pct_text}"
        self.pct_label.setText(pct_text)

        color_hex = device.battery_status_color
        self.pct_label.setStyleSheet(rem_to_px(f"""
            color: {color_hex};
            font-size: 1.05rem;
            font-weight: bold;
            background: transparent;
            background-color: transparent;
            border: none;
        """))

        # Update battery progress bar
        self.battery_bar.setValue(device.percentage)
        self.battery_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #222234;
                border: none;
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background-color: {color_hex};
                border-radius: 3px;
            }}
        """)

        # Update details label
        type_text = self.device.get_type_display_name(self.lang)
        state_text = self.device.get_battery_state_text(self.lang)
        model_name = self.device.model or type_text
        self.details_label.setText(f"{model_name} • {state_text}")

    def _on_toggled(self, checked: bool) -> None:
        """Handle switch toggle by user."""
        self._is_selected = checked
        self.display_toggled.emit(self.device.id, checked)

    def set_selected(self, selected: bool) -> None:
        """Programmatically update toggle state without triggering duplicate signals or animation flickers."""
        self._is_selected = selected
        if self.toggle.isChecked() != selected:
            self.toggle.blockSignals(True)
            self.toggle.setChecked(selected)
            self.toggle.blockSignals(False)
