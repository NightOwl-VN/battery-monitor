"""
Internationalization (i18n) module for Battery Monitor application.
Supports English (default) and Vietnamese (secondary) with seamless live language switching.
"""

from typing import Dict, Any

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        # App & Window
        "app_title": "Battery Monitor",
        "refresh_tooltip": "Refresh connected devices",
        "minimize_tooltip": "Minimize to Taskbar",
        "close_tooltip": "Hide to tray (right-click taskbar icon to exit)",
        "language_btn": "🌐 EN",
        "language_tooltip": "Current language: English (Click to switch to Vietnamese)",

        # Toolbar
        "stats_chip": "{connected} connected • {taskbar} on taskbar",
        "autostart_label": "Start with system",
        "autostart_tooltip": "Launch Battery Monitor automatically when system starts",
        "autoselect_label": "Auto-select",
        "autoselect_tooltip": "Automatically show newly connected devices on taskbar",
        "demo_label": "Demo",
        "demo_tooltip": "Enable simulated devices to test badges #1, #2, #3",

        # Section Header
        "section_title": "CONNECTED PERIPHERALS",
        "section_hint": "Toggle switch to show/hide on system taskbar",

        # Card & Device
        "taskbar_toggle": "Taskbar",
        "duplicate_tooltip": "Device #{index} of type {type}",

        # Device Types
        "type_mouse": "Mouse",
        "type_keyboard": "Keyboard",
        "type_headphones": "Headphones",
        "type_speaker": "Speaker",
        "type_gamepad": "Gamepad",
        "type_pen": "Stylus / Pen",
        "type_touchpad": "Touchpad",
        "type_phone": "Phone",
        "type_battery": "Laptop Battery",
        "type_other": "Peripheral",

        # Battery States
        "state_charging": "Charging",
        "state_full": "Fully Charged",
        "state_in_use": "In use",
        "state_connected": "Connected",

        # Empty State
        "empty_title": "No devices currently connected",
        "empty_desc": "Connect a Bluetooth mouse, keyboard, headphones, or other peripheral devices to monitor battery level.",

        # Toasts
        "toast_ready": "Ready.",
        "toast_updated": "Updated: {connected} connected ({taskbar} on taskbar)",
        "toast_minimized": "Minimized to system tray. Right-click taskbar icon to quit.",
        "toast_device_enabled": "'{name}' enabled on Taskbar",
        "toast_device_hidden": "'{name}' hidden from Taskbar",
        "toast_autostart_on": "Autostart on boot enabled",
        "toast_autostart_off": "Autostart on boot disabled",
        "toast_autostart_error": "Failed to update autostart setting",
        "toast_autoselect_on": "Auto-select new devices enabled",
        "toast_autoselect_off": "Auto-select new devices disabled",
        "toast_demo_on": "Demo mode enabled",
        "toast_demo_off": "Demo mode disabled",
        "toast_lang_changed": "Language switched to English",
        "last_update": "Updated: {time}",

        # Tray Menu
        "tray_header": "🔋 {name}{dup}: {pct}% ({state})",
        "tray_open": "Open Dashboard",
        "tray_refresh": "Refresh Now",
        "tray_autostart": "Start with System",
        "tray_quit": "Quit Application"
    },
    "vi": {
        # App & Window
        "app_title": "Battery Monitor",
        "refresh_tooltip": "Làm mới danh sách thiết bị",
        "minimize_tooltip": "Thu nhỏ vào Taskbar",
        "close_tooltip": "Ẩn vào khay hệ thống (chuột phải icon taskbar để thoát hẳn)",
        "language_btn": "🌐 VI",
        "language_tooltip": "Ngôn ngữ hiện tại: Tiếng Việt (Bấm để chuyển sang English)",

        # Toolbar
        "stats_chip": "{connected} kết nối • {taskbar} taskbar",
        "autostart_label": "Khởi động cùng máy",
        "autostart_tooltip": "Tự động chạy Battery Monitor khi khởi động máy tính",
        "autoselect_label": "Tự chọn mới",
        "autoselect_tooltip": "Tự động hiển thị lên taskbar khi có thiết bị mới",
        "demo_label": "Mô phỏng",
        "demo_tooltip": "Bật thiết bị mô phỏng để thử nghiệm số #1, #2, #3",

        # Section Header
        "section_title": "THIẾT BỊ ĐANG KẾT NỐI",
        "section_hint": "Gạt công tắc để hiện/ẩn trên taskbar",

        # Card & Device
        "taskbar_toggle": "Taskbar",
        "duplicate_tooltip": "Thiết bị số #{index} cùng loại {type}",

        # Device Types
        "type_mouse": "Chuột",
        "type_keyboard": "Bàn phím",
        "type_headphones": "Tai nghe",
        "type_speaker": "Loa",
        "type_gamepad": "Tay cầm chơi game",
        "type_pen": "Bút vẽ / Stylus",
        "type_touchpad": "Bàn rê cảm ứng",
        "type_phone": "Điện thoại",
        "type_battery": "Pin máy tính",
        "type_other": "Thiết bị ngoại vi",

        # Battery States
        "state_charging": "Đang sạc",
        "state_full": "Đã sạc đầy",
        "state_in_use": "Đang sử dụng",
        "state_connected": "Đã kết nối",

        # Empty State
        "empty_title": "Không có thiết bị nào đang kết nối",
        "empty_desc": "Hãy kết nối chuột, bàn phím, tai nghe hoặc các thiết bị Bluetooth ngoại vi để theo dõi pin.",

        # Toasts
        "toast_ready": "Đang sẵn sàng.",
        "toast_updated": "Đã cập nhật: {connected} thiết bị kết nối ({taskbar} trên taskbar)",
        "toast_minimized": "Đã ẩn vào khay hệ thống. Chuột phải icon taskbar để thoát hẳn.",
        "toast_device_enabled": "'{name}' đã bật trên Taskbar",
        "toast_device_hidden": "'{name}' đã ẩn khỏi Taskbar",
        "toast_autostart_on": "Đã bật khởi động cùng máy",
        "toast_autostart_off": "Đã tắt khởi động cùng máy",
        "toast_autostart_error": "Lỗi cập nhật khởi động cùng máy",
        "toast_autoselect_on": "Bật tự động chọn thiết bị mới",
        "toast_autoselect_off": "Tắt tự động chọn thiết bị mới",
        "toast_demo_on": "Đã bật thiết bị mô phỏng",
        "toast_demo_off": "Đã tắt thiết bị mô phỏng",
        "toast_lang_changed": "Đã chuyển ngôn ngữ sang Tiếng Việt",
        "last_update": "Cập nhật: {time}",

        # Tray Menu
        "tray_header": "🔋 {name}{dup}: {pct}% ({state})",
        "tray_open": "Mở bảng điều khiển",
        "tray_refresh": "Làm mới ngay",
        "tray_autostart": "Khởi động cùng hệ thống",
        "tray_quit": "Thoát ứng dụng"
    }
}


def t(key: str, lang: str = "en", **kwargs: Any) -> str:
    """
    Translate a key into the requested language, with fallback to English.
    Supports str.format kwargs interpolation.
    """
    locale_dict = TRANSLATIONS.get(lang) or TRANSLATIONS["en"]
    template = locale_dict.get(key)
    if template is None:
        template = TRANSLATIONS["en"].get(key, key)
    if kwargs:
        try:
            return template.format(**kwargs)
        except Exception:
            return template
    return template
