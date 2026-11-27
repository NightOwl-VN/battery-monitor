"""
Unit tests for Internationalization (i18n) and language switching.
"""

import unittest
import tempfile
from pathlib import Path

from PyQt5.QtWidgets import QApplication

from battery_monitor.i18n import t, TRANSLATIONS
from battery_monitor.config import ConfigManager
from battery_monitor.detector import DeviceDetector
from battery_monitor.autostart import AutostartManager
from battery_monitor.tray_manager import TrayManager
from battery_monitor.ui.main_window import MainWindow
from battery_monitor.device import BatteryDevice


class TestI18n(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_translations_coverage(self):
        """Ensure both English and Vietnamese have identical keys."""
        en_keys = set(TRANSLATIONS["en"].keys())
        vi_keys = set(TRANSLATIONS["vi"].keys())
        self.assertEqual(en_keys, vi_keys, f"Missing keys in i18n: {en_keys ^ vi_keys}")

    def test_translation_helper(self):
        """Test t() function with English, Vietnamese, and formatting."""
        # Default English
        self.assertEqual(t("autostart_label", "en"), "Start with system")
        # Vietnamese
        self.assertEqual(t("autostart_label", "vi"), "Khởi động cùng máy")

        # Formatting
        en_stats = t("stats_chip", "en", connected=2, taskbar=1)
        self.assertIn("2 connected", en_stats)
        self.assertIn("1 on taskbar", en_stats)

        vi_stats = t("stats_chip", "vi", connected=2, taskbar=1)
        self.assertIn("2 kết nối", vi_stats)
        self.assertIn("1 taskbar", vi_stats)

    def test_device_model_language(self):
        """Test BatteryDevice returns localized names and states."""
        dev = BatteryDevice(
            id="test_mouse",
            name="Logitech Mouse",
            device_type="mouse",
            percentage=80,
            is_charging=False,
            state="discharging"
        )
        self.assertEqual(dev.get_type_display_name("en"), "Mouse")
        self.assertEqual(dev.get_type_display_name("vi"), "Chuột")
        self.assertEqual(dev.get_battery_state_text("en"), "In use")
        self.assertEqual(dev.get_battery_state_text("vi"), "Đang sử dụng")

    def test_live_language_switching(self):
        """Test toggling language button updates UI dynamically."""
        temp_dir = tempfile.TemporaryDirectory()
        config_path = Path(temp_dir.name) / "test_config.json"
        config_mgr = ConfigManager(config_path=config_path)
        self.assertEqual(config_mgr.language, "en")

        detector = DeviceDetector(demo_mode=True)
        autostart = AutostartManager()
        tray = TrayManager(autostart_mgr=autostart)

        win = MainWindow(config_mgr, detector, tray, autostart)
        self.assertEqual(win.lang, "en")
        self.assertEqual(win.btn_lang.text(), "🌐 EN")
        self.assertEqual(win.lbl_auto_boot.text(), "Start with system")

        # Click language toggle button to switch to Vietnamese
        win.btn_lang.click()
        self.assertEqual(win.lang, "vi")
        self.assertEqual(config_mgr.language, "vi")
        self.assertEqual(win.btn_lang.text(), "🌐 VI")
        self.assertEqual(win.lbl_auto_boot.text(), "Khởi động cùng máy")

        # Click again to switch back to English
        win.btn_lang.click()
        self.assertEqual(win.lang, "en")
        self.assertEqual(config_mgr.language, "en")
        self.assertEqual(win.btn_lang.text(), "🌐 EN")
        self.assertEqual(win.lbl_auto_boot.text(), "Start with system")

        tray.cleanup()
        temp_dir.cleanup()


if __name__ == "__main__":
    unittest.main()
