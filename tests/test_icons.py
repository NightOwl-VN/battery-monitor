"""
Unit tests for IconGenerator.
"""

import unittest
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from battery_monitor.device import BatteryDevice
from battery_monitor.icon_generator import IconGenerator


class TestIconGenerator(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Initialize QApplication for QPixmap and QPainter tests
        cls.app = QApplication.instance() or QApplication([])

    def test_battery_color_mapping(self):
        """Test semantic color returned for various percentages."""
        # High battery (>= 50%) -> Green
        self.assertEqual(IconGenerator.get_battery_color(85).name(), IconGenerator.COLOR_HIGH.name())
        self.assertEqual(IconGenerator.get_battery_color(50).name(), IconGenerator.COLOR_HIGH.name())

        # Medium battery (20-49%) -> Amber
        self.assertEqual(IconGenerator.get_battery_color(49).name(), IconGenerator.COLOR_MEDIUM.name())
        self.assertEqual(IconGenerator.get_battery_color(20).name(), IconGenerator.COLOR_MEDIUM.name())

        # Low battery (< 20%) -> Red
        self.assertEqual(IconGenerator.get_battery_color(19).name(), IconGenerator.COLOR_LOW.name())
        self.assertEqual(IconGenerator.get_battery_color(5).name(), IconGenerator.COLOR_LOW.name())

        # Charging -> Cyan
        self.assertEqual(IconGenerator.get_battery_color(10, is_charging=True).name(), IconGenerator.COLOR_CHARGING.name())

    def test_tray_icon_generation_all_types(self):
        """Verify icon generation for all device types and layout styles."""
        types = ["mouse", "keyboard", "headphones", "speaker", "gamepad", "pen", "battery", "phone", "other"]
        styles = ["system", "percent_badge", "stacked"]

        for d_type in types:
            for style in styles:
                # With duplicate badge
                dev_with_dup = BatteryDevice(
                    id=f"test_{d_type}",
                    name=f"Test {d_type}",
                    device_type=d_type,
                    percentage=75,
                    duplicate_index=2
                )
                icon = IconGenerator.create_tray_icon(dev_with_dup, style=style)
                self.assertIsInstance(icon, QIcon)
                self.assertFalse(icon.isNull())

                # Without duplicate badge
                dev_no_dup = BatteryDevice(
                    id=f"test_{d_type}_no_dup",
                    name=f"Test {d_type}",
                    device_type=d_type,
                    percentage=45,
                    duplicate_index=None
                )
                icon_no_dup = IconGenerator.create_tray_icon(dev_no_dup, style=style)
                self.assertIsInstance(icon_no_dup, QIcon)
                self.assertFalse(icon_no_dup.isNull())

    def test_app_logo_generation(self):
        """Test generation of app logo pixmap."""
        logo = IconGenerator.create_app_logo(64)
        self.assertFalse(logo.isNull())
        self.assertEqual(logo.width(), 64)
        self.assertEqual(logo.height(), 64)


if __name__ == "__main__":
    unittest.main()
