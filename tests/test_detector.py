"""
Unit tests for DeviceDetector and duplicate index assignment.
"""

import unittest
from battery_monitor.device import BatteryDevice
from battery_monitor.detector import DeviceDetector


class TestDeviceDetector(unittest.TestCase):

    def test_duplicate_indices_single_device(self):
        """Single device of a type should have duplicate_index = None."""
        devices = [
            BatteryDevice(id="m1", name="Mouse 1", device_type="mouse", percentage=80),
            BatteryDevice(id="k1", name="Keyboard 1", device_type="keyboard", percentage=90)
        ]
        DeviceDetector.assign_duplicate_indices(devices)

        self.assertIsNone(devices[0].duplicate_index)
        self.assertEqual(devices[0].duplicate_label, "")
        self.assertIsNone(devices[1].duplicate_index)
        self.assertEqual(devices[1].duplicate_label, "")

    def test_duplicate_indices_multiple_same_type(self):
        """Multiple devices of same type must be assigned 1, 2, 3..."""
        devices = [
            BatteryDevice(id="m_b", name="Logitech Anywhere", device_type="mouse", percentage=50),
            BatteryDevice(id="m_a", name="Apple Magic Mouse", device_type="mouse", percentage=70),
            BatteryDevice(id="m_c", name="Razer Viper", device_type="mouse", percentage=95),
            BatteryDevice(id="k1", name="Keychron", device_type="keyboard", percentage=85),
            BatteryDevice(id="sp1", name="JBL Go", device_type="speaker", percentage=30),
            BatteryDevice(id="sp2", name="JBL Flip", device_type="speaker", percentage=60),
        ]
        DeviceDetector.assign_duplicate_indices(devices)

        # Mice: Apple Magic Mouse (#1), Logitech Anywhere (#2), Razer Viper (#3)
        mice = [d for d in devices if d.device_type == "mouse"]
        mice.sort(key=lambda d: d.duplicate_index)
        self.assertEqual(len(mice), 3)
        self.assertEqual(mice[0].name, "Apple Magic Mouse")
        self.assertEqual(mice[0].duplicate_index, 1)
        self.assertEqual(mice[0].duplicate_label, "#1")

        self.assertEqual(mice[1].name, "Logitech Anywhere")
        self.assertEqual(mice[1].duplicate_index, 2)
        self.assertEqual(mice[1].duplicate_label, "#2")

        self.assertEqual(mice[2].name, "Razer Viper")
        self.assertEqual(mice[2].duplicate_index, 3)
        self.assertEqual(mice[2].duplicate_label, "#3")

        # Keyboard: only 1, so None
        keyboard = [d for d in devices if d.device_type == "keyboard"][0]
        self.assertIsNone(keyboard.duplicate_index)

        # Speakers: 2 speakers -> #1 and #2
        speakers = [d for d in devices if d.device_type == "speaker"]
        speakers.sort(key=lambda d: d.duplicate_index)
        self.assertEqual(len(speakers), 2)
        self.assertEqual(speakers[0].name, "JBL Flip")
        self.assertEqual(speakers[0].duplicate_index, 1)
        self.assertEqual(speakers[1].name, "JBL Go")
        self.assertEqual(speakers[1].duplicate_index, 2)

    def test_device_classification_heuristic(self):
        """Test heuristic name classification."""
        detector = DeviceDetector(demo_mode=False)
        self.assertEqual(detector._classify_from_name("Logitech G502 LIGHTSPEED"), "mouse")
        self.assertEqual(detector._classify_from_name("Keychron K2 Mechanical Keyboard"), "keyboard")
        self.assertEqual(detector._classify_from_name("Sony WH-1000XM4 Headset"), "headphones")
        self.assertEqual(detector._classify_from_name("JBL Charge 5 Portable Speaker"), "speaker")
        self.assertEqual(detector._classify_from_name("Sony DualSense Wireless Controller"), "gamepad")
        self.assertEqual(detector._classify_from_name("Apple Pencil 2"), "pen")

    def test_demo_devices(self):
        """Test demo devices generation."""
        detector = DeviceDetector(demo_mode=True)
        devs = detector.detect_devices()
        self.assertTrue(len(devs) >= 5)
        demo_items = [d for d in devs if d.is_demo]
        self.assertTrue(len(demo_items) >= 5)


if __name__ == "__main__":
    unittest.main()
