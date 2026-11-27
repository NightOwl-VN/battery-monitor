"""
Modern dark theme styles for the Battery Monitor application.
Adheres to:
- Font sizes in rem units (1rem = 16px base)
- Dimensions, paddings, and margins in px
- All comments in English
- Scaled to compact 2/3 proportion with clean, readable aesthetics
"""

import re

# Base pixel size for converting 1rem -> px so Qt Style Sheet parser renders crisp, properly-sized fonts
BASE_FONT_PX = 16


def rem_to_px(stylesheet: str, base_px: int = BASE_FONT_PX) -> str:
    """
    Qt Style Sheets (QSS) do not natively parse 'rem' units.
    Translates rem font specifications (e.g. '0.95rem') into exact px ('15px')
    so Qt renders properly scaled fonts while keeping styling defined in rem.
    """
    return re.sub(
        r'([\d\.]+)rem',
        lambda m: f"{int(round(float(m.group(1)) * base_px))}px",
        stylesheet
    )


# Stylesheet defined strictly in rem for font-size and px for layout/spacing
_STYLESHEET_TEMPLATE = """
/* Frameless Window Root with dark background and rounded corners */
QFrame#WindowRoot {
    background-color: #12121e;
    border: 1px solid #2a2a3e;
    border-radius: 12px;
}

/* Custom Title Bar */
QFrame#CustomTitleBar {
    background-color: #181827;
    border-top-left-radius: 12px;
    border-top-right-radius: 12px;
    border-bottom: 1px solid #222234;
    padding: 6px 14px;
}

QLabel#WindowTitle {
    color: #ffffff;
    font-size: 0.95rem;
    font-weight: bold;
    background: transparent;
    background-color: transparent;
}

QPushButton.TitleBarBtn {
    background-color: transparent;
    color: #a6adc8;
    border: none;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 0.85rem;
    font-weight: bold;
}

QPushButton.TitleBarBtn:hover {
    background-color: #2a2a3e;
    color: #ffffff;
}

QPushButton#LangBtn {
    background-color: #222236;
    color: #cdd6f4;
    border: 1px solid #363750;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 0.75rem;
    font-weight: bold;
}

QPushButton#LangBtn:hover {
    background-color: #31324c;
    color: #89b4fa;
    border: 1px solid #4f527d;
}

QPushButton#CloseBtn:hover {
    background-color: #ef4444;
    color: #ffffff;
}

/* Compact Toolbar */
QFrame#CompactToolbar {
    background-color: #161624;
    border: 1px solid #26263c;
    border-radius: 10px;
    padding: 8px 14px;
}

QLabel.ToolLabel {
    color: #9399b2;
    font-size: 0.75rem;
    font-weight: 600;
    background: transparent;
    background-color: transparent;
}

QLabel.StatChip {
    background-color: #222236;
    color: #89b4fa;
    border: 1px solid #31324c;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 0.75rem;
    font-weight: bold;
    background: #222236;
}

/* Section Header */
QLabel.SectionHeader {
    color: #89b4fa;
    font-size: 0.80rem;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    background: transparent;
    background-color: transparent;
}

/* Universal transparent background for all labels to eliminate dark/black background boxes */
QLabel {
    background-color: transparent;
    background: transparent;
    border: none;
}

/* Device List Scroll Area (Dark themed) */
QScrollArea {
    border: none;
    background-color: #12121e;
}

QWidget#CardsContainer {
    background-color: #12121e;
    border: none;
}

/* Compact 2/3 Device Card */
QFrame.DeviceCard, QFrame[class="DeviceCard"], DeviceCard {
    background-color: #181827;
    border: 1px solid #26263a;
    border-radius: 10px;
    padding: 10px 14px;
}

QFrame.DeviceCard:hover, QFrame[class="DeviceCard"]:hover, DeviceCard:hover {
    background-color: #1e1e32;
    border: 1px solid #383854;
}

QLabel.DeviceName {
    background-color: transparent;
    background: transparent;
    color: #ffffff;
    font-size: 0.95rem;
    font-weight: bold;
}

QLabel.DeviceDetails {
    background-color: transparent;
    background: transparent;
    color: #9399b2;
    font-size: 0.75rem;
}

QLabel.DeviceTypeBadge {
    background-color: #232336;
    color: #cdd6f4;
    border: 1px solid #363750;
    font-size: 0.70rem;
    font-weight: bold;
    border-radius: 4px;
    padding: 2px 6px;
}

QLabel.DuplicateBadge {
    background-color: #6366f1;
    color: #ffffff;
    font-size: 0.70rem;
    font-weight: bold;
    border-radius: 8px;
    padding: 1px 6px;
}

QLabel.BatteryPercentText {
    background-color: transparent;
    background: transparent;
    font-size: 1.05rem;
    font-weight: bold;
}

/* Buttons */
QPushButton {
    background-color: #222236;
    color: #cdd6f4;
    border: 1px solid #313248;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 0.75rem;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #2e2e46;
    color: #ffffff;
    border: 1px solid #444464;
}

QPushButton#RefreshSmallBtn {
    background-color: #222236;
    color: #89b4fa;
    border: 1px solid #313248;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 0.85rem;
    font-weight: bold;
}

QPushButton#RefreshSmallBtn:hover {
    background-color: #2c2c44;
    color: #b4befe;
}

/* ScrollBar */
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 6px;
    border-radius: 3px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #2a2a3e;
    min-height: 20px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #3e3e5c;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* Toast Bar */
QFrame#ToastBanner {
    background-color: #161624;
    border-top: 1px solid #222234;
    border-bottom-left-radius: 12px;
    border-bottom-right-radius: 12px;
    padding: 6px 14px;
}

QLabel#ToastText {
    color: #9399b2;
    font-size: 0.75rem;
    background: transparent;
    background-color: transparent;
}
"""

# Compile stylesheet to exact pixels for Qt's QSS renderer while strictly preserving rem units in source
MAIN_STYLESHEET = rem_to_px(_STYLESHEET_TEMPLATE, base_px=BASE_FONT_PX)
