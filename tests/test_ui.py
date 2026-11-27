"""
Unit tests for MainWindow and DeviceCard components.
"""

import unittest
import tempfile
from pathlib import Path

from PyQt5.QtWidgets import QApplication
from battery_monitor.config import ConfigManager
from battery_monitor.detector import DeviceDetector
from battery_monitor.autostart import AutostartManager
from battery_monitor.tray_manager import TrayManager
from battery_monitor.ui.main_window import MainWindow
from battery_monitor.ui.device_card import DeviceCard
from battery_monitor.device import BatteryDevice


class TestUIComponents(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config_file = Path(self.temp_dir.name) / "test_config.json"
        self.config_mgr = ConfigManager(config_path=self.config_file)
        self.config_mgr.demo_mode = True

        self.autostart_mgr = AutostartManager()
        self.detector = DeviceDetector(demo_mode=True)
        self.tray_mgr = TrayManager(autostart_mgr=self.autostart_mgr)

    def tearDown(self):
        self.tray_mgr.cleanup()
        self.temp_dir.cleanup()

    def test_main_window_instantiation_and_refresh(self):
        """Test MainWindow creates cards and updates without throwing exceptions."""
        window = MainWindow(
            config_mgr=self.config_mgr,
            detector=self.detector,
            tray_mgr=self.tray_mgr,
            autostart_mgr=self.autostart_mgr
        )
        self.assertTrue(len(window.devices) > 0)
        self.assertTrue(len(window.device_cards) > 0)

        # Check that cards have the correct duplicate indices
        mice_cards = [
            card for card in window.device_cards.values()
            if card.device.device_type == "mouse"
        ]
        self.assertTrue(len(mice_cards) >= 2)
        # Check duplicate badges are assigned
        for card in mice_cards:
            self.assertIsNotNone(card.device.duplicate_index)

        # Toggle a card
        first_id = list(window.device_cards.keys())[0]
        window._on_card_display_toggled(first_id, False)
        self.assertFalse(self.config_mgr.is_device_selected(first_id))

        window._on_card_display_toggled(first_id, True)
        self.assertTrue(self.config_mgr.is_device_selected(first_id))

        window.close()

    def test_device_card_signals(self):
        """Test DeviceCard signal emission."""
        dev = BatteryDevice(
            id="test_dev_1",
            name="Test Mouse",
            device_type="mouse",
            percentage=85,
            duplicate_index=1
        )
        card = DeviceCard(device=dev, is_selected=True)

        emitted_data = []
        card.display_toggled.connect(lambda dev_id, sel: emitted_data.append((dev_id, sel)))

        # Toggle switch
        card.toggle.setChecked(False)
        self.assertEqual(len(emitted_data), 1)
        self.assertEqual(emitted_data[0], ("test_dev_1", False))

        card.toggle.setChecked(True)
        self.assertEqual(len(emitted_data), 2)
        self.assertEqual(emitted_data[1], ("test_dev_1", True))


if __name__ == "__main__":
    unittest.main()
