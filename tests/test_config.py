"""
Unit tests for ConfigManager and AutostartManager.
"""

import unittest
import tempfile
from pathlib import Path

from battery_monitor.config import ConfigManager
from battery_monitor.autostart import AutostartManager


class TestConfigAndAutostart(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config_file = Path(self.temp_dir.name) / "test_config.json"
        self.config_mgr = ConfigManager(config_path=self.config_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_config_persistence(self):
        """Test setting and reloading configurations."""
        self.assertTrue(self.config_mgr.auto_select_new)
        self.config_mgr.auto_select_new = False

        self.config_mgr.set_device_selected("mouse_1", True)
        self.config_mgr.set_device_selected("keyboard_1", True)
        self.assertTrue(self.config_mgr.is_device_selected("mouse_1"))
        self.assertTrue(self.config_mgr.is_device_selected("keyboard_1"))

        self.config_mgr.set_device_selected("mouse_1", False)
        self.assertFalse(self.config_mgr.is_device_selected("mouse_1"))

        # Reload from disk into a new ConfigManager
        reloaded = ConfigManager(config_path=self.config_file)
        self.assertFalse(reloaded.auto_select_new)
        self.assertFalse(reloaded.is_device_selected("mouse_1"))
        self.assertTrue(reloaded.is_device_selected("keyboard_1"))

    def test_device_preferences_on_reconnect(self):
        """Test that user preference is preserved and restored upon reconnection."""
        dev_id = "mouse_logitech_mx4"
        # First connect: default selection is auto_select_new (True)
        self.assertTrue(self.config_mgr.get_device_selection(dev_id))

        # User toggles it off
        self.config_mgr.set_device_preference(dev_id, False)
        self.assertFalse(self.config_mgr.get_device_selection(dev_id))

        # Reconnect: reload config and check
        reloaded = ConfigManager(config_path=self.config_file)
        self.assertFalse(reloaded.get_device_selection(dev_id))

        # User toggles back on
        reloaded.set_device_preference(dev_id, True)
        self.assertTrue(reloaded.get_device_selection(dev_id))

    def test_autostart_manager(self):
        """Test autostart desktop entry writing and deletion."""
        temp_desktop = Path(self.temp_dir.name) / "autostart" / "battery-monitor.desktop"
        mgr = AutostartManager()
        mgr.desktop_file_path = temp_desktop
        mgr.AUTOSTART_DIR = temp_desktop.parent

        self.assertFalse(mgr.is_autostart_enabled())

        # Enable autostart
        res = mgr.set_autostart(True)
        self.assertTrue(res)
        self.assertTrue(mgr.is_autostart_enabled())
        self.assertTrue(temp_desktop.exists())

        # Disable autostart
        res = mgr.set_autostart(False)
        self.assertTrue(res)
        self.assertFalse(mgr.is_autostart_enabled())
        self.assertFalse(temp_desktop.exists())


if __name__ == "__main__":
    unittest.main()
