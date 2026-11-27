"""
Device detector for battery-powered connected peripherals and devices.
Integrates with UPower (DBus), BlueZ (DBus), and Linux sysfs power_supply.
Filters out disconnected devices to ensure only currently connected devices are listed.
"""

import os
import re
from typing import Dict, List, Optional
import dbus
from dbus.mainloop.glib import DBusGMainLoop

from .device import BatteryDevice


class DeviceDetector:
    """Discovers and monitors battery levels of connected devices."""

    # UPower device types (from freedesktop.org UPower spec)
    UPOWER_TYPE_MAP = {
        1: "line_power",
        2: "battery",
        3: "ups",
        4: "monitor",
        5: "mouse",
        6: "keyboard",
        7: "pda",
        8: "phone",
        9: "media_player",
        10: "tablet",
        11: "computer",
        12: "gamepad",
        13: "pen",
        14: "touchpad",
        15: "modem",
        16: "network",
        17: "headphones",
        18: "headphones",
        19: "speaker",
    }

    # UPower state enum
    UPOWER_STATE_MAP = {
        1: "charging",
        2: "discharging",
        3: "empty",
        4: "full",
        5: "charging",
        6: "discharging"
    }

    def __init__(self, demo_mode: bool = False):
        self.demo_mode = demo_mode
        self._system_bus = None
        self._init_dbus()

    def _init_dbus(self) -> None:
        """Initialize DBus connection with fallback."""
        try:
            try:
                from PyQt5.QtCore import QCoreApplication
                if QCoreApplication.instance() is not None:
                    from dbus.mainloop.pyqt5 import DBusQtMainLoop
                    DBusQtMainLoop(set_as_default=True)
                else:
                    DBusGMainLoop(set_as_default=True)
            except Exception:
                DBusGMainLoop(set_as_default=True)
            self._system_bus = dbus.SystemBus()
        except Exception as e:
            try:
                self._system_bus = dbus.SystemBus()
            except Exception as e2:
                print(f"[DeviceDetector] DBus init warning: {e2}")
                self._system_bus = None

    def setup_change_listener(self, on_change_callback) -> bool:
        """
        Subscribe to UPower and BlueZ D-Bus signals for real-time reactivity.
        Automatically detects when devices connect, disconnect, or reconnect without manual refresh.
        """
        if self._system_bus is None:
            return False

        def _signal_handler(*args, **kwargs):
            try:
                on_change_callback()
            except Exception as err:
                print(f"[DeviceDetector] Signal callback error: {err}")

        try:
            # 1. UPower device lifecycle signals
            self._system_bus.add_signal_receiver(
                _signal_handler,
                signal_name="DeviceAdded",
                dbus_interface="org.freedesktop.UPower",
                bus_name="org.freedesktop.UPower"
            )
            self._system_bus.add_signal_receiver(
                _signal_handler,
                signal_name="DeviceRemoved",
                dbus_interface="org.freedesktop.UPower",
                bus_name="org.freedesktop.UPower"
            )
            self._system_bus.add_signal_receiver(
                _signal_handler,
                signal_name="PropertiesChanged",
                dbus_interface="org.freedesktop.DBus.Properties",
                bus_name="org.freedesktop.UPower"
            )

            # 2. BlueZ Bluetooth connection and device lifecycle signals
            self._system_bus.add_signal_receiver(
                _signal_handler,
                signal_name="InterfacesAdded",
                dbus_interface="org.freedesktop.DBus.ObjectManager",
                bus_name="org.bluez"
            )
            self._system_bus.add_signal_receiver(
                _signal_handler,
                signal_name="InterfacesRemoved",
                dbus_interface="org.freedesktop.DBus.ObjectManager",
                bus_name="org.bluez"
            )
            self._system_bus.add_signal_receiver(
                _signal_handler,
                signal_name="PropertiesChanged",
                dbus_interface="org.freedesktop.DBus.Properties",
                bus_name="org.bluez"
            )
            return True
        except Exception as e:
            print(f"[DeviceDetector] Warning: Could not register DBus signals: {e}")
            return False

    def detect_devices(self, include_internal: bool = False) -> List[BatteryDevice]:
        """
        Detect all currently connected devices with battery information.
        Excludes disconnected or offline devices.
        """
        devices_map: Dict[str, BatteryDevice] = {}

        # 1. Detect from UPower (with connection check)
        upower_devs = self._scan_upower()
        for dev in upower_devs:
            if dev.connected:
                devices_map[dev.id] = dev

        # 2. Detect from BlueZ (complements or enriches bluetooth devices)
        bluez_devs = self._scan_bluez()
        for b_dev in bluez_devs:
            if not b_dev.connected:
                continue
            matched = False
            for uid, dev in devices_map.items():
                if b_dev.native_path and b_dev.native_path in dev.native_path:
                    if b_dev.name and (not dev.name or dev.name == dev.model):
                        dev.name = b_dev.name
                    matched = True
                    break
            if not matched:
                devices_map[b_dev.id] = b_dev

        # 3. Detect from sysfs power_supply
        sysfs_devs = self._scan_sysfs()
        for s_dev in sysfs_devs:
            if s_dev.connected and s_dev.id not in devices_map:
                devices_map[s_dev.id] = s_dev

        # Filter internal battery if not requested
        result: List[BatteryDevice] = []
        for dev in devices_map.values():
            if dev.is_internal_battery and not include_internal:
                continue
            if dev.connected:
                result.append(dev)

        # 4. Include demo devices if demo mode is explicitly enabled
        if self.demo_mode:
            demo_devices = self._get_demo_devices()
            result.extend(demo_devices)

        # Sort predictably by type, then name
        result.sort(key=lambda d: (d.device_type, d.name, d.id))

        return result

    def _scan_upower(self) -> List[BatteryDevice]:
        """Scan devices via org.freedesktop.UPower."""
        devices: List[BatteryDevice] = []
        if not self._system_bus:
            return devices

        try:
            upower_obj = self._system_bus.get_object('org.freedesktop.UPower', '/org/freedesktop/UPower')
            upower_iface = dbus.Interface(upower_obj, 'org.freedesktop.UPower')
            dev_paths = upower_iface.EnumerateDevices()

            for path in dev_paths:
                try:
                    dev_obj = self._system_bus.get_object('org.freedesktop.UPower', path)
                    props_iface = dbus.Interface(dev_obj, 'org.freedesktop.DBus.Properties')
                    props = props_iface.GetAll('org.freedesktop.UPower.Device')

                    dev_type_code = int(props.get('Type', 0))
                    # Skip Line Power (AC adapters)
                    if dev_type_code == 1:
                        continue

                    # Check presence
                    is_present = bool(props.get('IsPresent', True))
                    if not is_present:
                        continue

                    native_path = str(props.get('NativePath', '')).strip()
                    serial = str(props.get('Serial', '')).strip()

                    # Strictly verify connection state for Bluetooth or external peripheral
                    if not self._is_bluetooth_path_or_mac_connected(path, native_path, serial):
                        continue

                    raw_percentage = float(props.get('Percentage', 0.0))
                    percentage = max(0, min(100, int(round(raw_percentage))))

                    is_power_supply = bool(props.get('PowerSupply', False))
                    is_internal = (dev_type_code == 2 and is_power_supply)

                    # If not internal battery and percentage is 0 and unknown state, likely offline
                    state_code = int(props.get('State', 0))
                    if not is_internal and percentage == 0 and state_code == 0:
                        continue

                    model = str(props.get('Model', '')).strip()
                    vendor = str(props.get('Vendor', '')).strip()

                    state = self.UPOWER_STATE_MAP.get(state_code, "unknown")
                    is_charging = (state == "charging")

                    device_type = self._classify_device(
                        type_code=dev_type_code,
                        model=model,
                        native_path=native_path
                    )

                    name = model
                    if not name:
                        name = f"{vendor} {device_type.capitalize()}".strip()
                    if not name or name == device_type.capitalize():
                        name = self._generate_fallback_name(device_type, path)

                    dev_id = f"upower_{path.split('/')[-1]}"

                    devices.append(BatteryDevice(
                        id=dev_id,
                        name=name,
                        device_type=device_type,
                        percentage=percentage,
                        is_charging=is_charging,
                        state=state,
                        model=model,
                        vendor=vendor,
                        serial=serial,
                        native_path=native_path,
                        is_internal_battery=is_internal,
                        connected=is_connected
                    ))
                except Exception:
                    continue
        except Exception as e:
            print(f"[DeviceDetector] UPower scan error: {e}")

        return devices

    def _is_bluetooth_path_or_mac_connected(self, path: str, native_path: str, serial: str) -> bool:
        """Check whether a Bluetooth device identified by path, native_path or serial is connected."""
        if not self._system_bus:
            return True

        # 1. Direct BlueZ path
        if native_path and native_path.startswith('/org/bluez'):
            return self._check_bluez_connected(native_path)

        # 2. Match dev_XX_XX_XX_XX_XX_XX in path, native_path or serial
        import re
        target_str = f"{path} {native_path} {serial}"
        m = re.search(r'([0-9A-Fa-f]{2}[:_][0-9A-Fa-f]{2}[:_][0-9A-Fa-f]{2}[:_][0-9A-Fa-f]{2}[:_][0-9A-Fa-f]{2}[:_][0-9A-Fa-f]{2})', target_str)
        if m:
            clean_suffix = "dev_" + m.group(1).replace(':', '_').upper()
            try:
                bluez_obj = self._system_bus.get_object('org.bluez', '/')
                om = dbus.Interface(bluez_obj, 'org.freedesktop.DBus.ObjectManager')
                managed = om.GetManagedObjects()
                for b_path, ifaces in managed.items():
                    if clean_suffix in b_path.upper() and 'org.bluez.Device1' in ifaces:
                        return bool(ifaces['org.bluez.Device1'].get('Connected', False))
            except Exception:
                pass

        return True

    def _check_bluez_connected(self, bluez_path: str) -> bool:
        """Check whether a bluetooth device is actively connected."""
        if not self._system_bus or not bluez_path:
            return True
        try:
            b_obj = self._system_bus.get_object('org.bluez', bluez_path)
            b_props = dbus.Interface(b_obj, 'org.freedesktop.DBus.Properties')
            return bool(b_props.Get('org.bluez.Device1', 'Connected'))
        except Exception:
            # If path doesn't exist or query fails, device is not connected
            return False

    def _scan_bluez(self) -> List[BatteryDevice]:
        """Scan Bluetooth devices via org.bluez ObjectManager."""
        devices: List[BatteryDevice] = []
        if not self._system_bus:
            return devices

        try:
            bluez_obj = self._system_bus.get_object('org.bluez', '/')
            om = dbus.Interface(bluez_obj, 'org.freedesktop.DBus.ObjectManager')
            managed_objects = om.GetManagedObjects()

            for path, ifaces in managed_objects.items():
                if 'org.bluez.Battery1' in ifaces and 'org.bluez.Device1' in ifaces:
                    dev_props = ifaces['org.bluez.Device1']
                    bat_props = ifaces['org.bluez.Battery1']

                    # Strictly check connection state
                    connected = bool(dev_props.get('Connected', False))
                    if not connected:
                        continue

                    raw_pct = bat_props.get('Percentage', 0)
                    pct = int(raw_pct) if isinstance(raw_pct, (int, float)) else ord(raw_pct) if isinstance(raw_pct, bytes) else 0
                    pct = max(0, min(100, pct))

                    name = str(dev_props.get('Alias', dev_props.get('Name', 'Bluetooth Device'))).strip()
                    icon = str(dev_props.get('Icon', '')).strip()
                    address = str(dev_props.get('Address', '')).strip()

                    device_type = self._classify_bluetooth_device(name=name, icon=icon)
                    dev_id = f"bluez_{address.replace(':', '_')}"

                    devices.append(BatteryDevice(
                        id=dev_id,
                        name=name,
                        device_type=device_type,
                        percentage=pct,
                        is_charging=False,
                        state="discharging",
                        model=name,
                        native_path=path,
                        is_internal_battery=False,
                        connected=True
                    ))
        except Exception as e:
            print(f"[DeviceDetector] BlueZ scan error: {e}")

        return devices

    def _scan_sysfs(self) -> List[BatteryDevice]:
        """Scan /sys/class/power_supply for peripheral batteries."""
        devices: List[BatteryDevice] = []
        base_path = "/sys/class/power_supply"
        if not os.path.isdir(base_path):
            return devices

        try:
            for entry in os.listdir(base_path):
                if entry.startswith("AC") or entry.startswith("BAT"):
                    continue

                full_path = os.path.join(base_path, entry)
                cap_file = os.path.join(full_path, "capacity")
                if not os.path.isfile(cap_file):
                    continue

                # Check online status if file exists (0 = offline/disconnected)
                online_file = os.path.join(full_path, "online")
                if os.path.isfile(online_file):
                    try:
                        with open(online_file, "r") as f:
                            if f.read().strip() == "0":
                                continue
                    except Exception:
                        pass

                try:
                    with open(cap_file, "r") as f:
                        pct = int(f.read().strip())
                except Exception:
                    continue

                status_file = os.path.join(full_path, "status")
                state = "discharging"
                if os.path.isfile(status_file):
                    try:
                        with open(status_file, "r") as f:
                            status_text = f.read().strip().lower()
                            if "offline" in status_text or "not charging" in status_text and pct == 0:
                                continue
                            if "charging" in status_text:
                                state = "charging"
                            elif "full" in status_text:
                                state = "full"
                    except Exception:
                        pass

                model_file = os.path.join(full_path, "model_name")
                name = entry
                if os.path.isfile(model_file):
                    try:
                        with open(model_file, "r") as f:
                            name = f.read().strip()
                    except Exception:
                        pass

                device_type = self._classify_from_name(name)

                devices.append(BatteryDevice(
                    id=f"sysfs_{entry}",
                    name=name,
                    device_type=device_type,
                    percentage=pct,
                    is_charging=(state == "charging"),
                    state=state,
                    model=name,
                    native_path=full_path,
                    is_internal_battery=False,
                    connected=True
                ))
        except Exception as e:
            print(f"[DeviceDetector] Sysfs scan error: {e}")

        return devices

    def _classify_device(self, type_code: int, model: str, native_path: str) -> str:
        """Classify device into one of standard types based on UPower type and names."""
        mapped = self.UPOWER_TYPE_MAP.get(type_code)
        if mapped and mapped != "unknown":
            return mapped

        return self._classify_from_name(f"{model} {native_path}")

    def _classify_bluetooth_device(self, name: str, icon: str) -> str:
        """Classify Bluetooth device using icon string and name."""
        icon_lower = icon.lower()
        if "mouse" in icon_lower:
            return "mouse"
        if "keyboard" in icon_lower:
            return "keyboard"
        if "headset" in icon_lower or "headphones" in icon_lower:
            return "headphones"
        if "speaker" in icon_lower or "audio" in icon_lower:
            return "speaker"
        if "gamepad" in icon_lower or "gaming" in icon_lower or "joystick" in icon_lower:
            return "gamepad"

        return self._classify_from_name(name)

    def _classify_from_name(self, text: str) -> str:
        """Heuristic classification from name/model strings."""
        t = text.lower()
        if any(w in t for w in ["mouse", "chuột", "trackball", "master 3", "master 4", "anywhere", "g502", "g304", "deathadder"]):
            return "mouse"
        if any(w in t for w in ["keyboard", "bàn phím", "keychron", "k380", "k375", "mx keys", "g915", "ducky"]):
            return "keyboard"
        if any(w in t for w in ["headphone", "headset", "tai nghe", "buds", "earbuds", "airpods", "wh-1000", "wf-1000", "freebuds", "bose"]):
            return "headphones"
        if any(w in t for w in ["speaker", "loa", "soundbar", "jbl", "flip", "charge", "charge 5", "boombox", "marshall", "echo"]):
            return "speaker"
        if any(w in t for w in ["controller", "gamepad", "tay cầm", "dualshock", "dualsense", "xbox", "nintendo"]):
            return "gamepad"
        if any(w in t for w in ["pen", "stylus", "pencil", "wacom", "huion"]):
            return "pen"
        if any(w in t for w in ["touchpad", "trackpad", "magic trackpad"]):
            return "touchpad"
        if any(w in t for w in ["phone", "điện thoại", "iphone", "galaxy", "pixel", "xiaomi"]):
            return "phone"

        return "other"

    def _generate_fallback_name(self, device_type: str, path: str) -> str:
        """Generate friendly name if none provided."""
        suffix = path.split('_')[-1][:6] if '_' in path else path.split('/')[-1][:6]
        type_names = {
            "mouse": "Chuột không dây",
            "keyboard": "Bàn phím không dây",
            "headphones": "Tai nghe Bluetooth",
            "speaker": "Loa Bluetooth",
            "gamepad": "Tay cầm chơi game",
            "pen": "Bút cảm ứng",
            "other": "Thiết bị ngoại vi"
        }
        return f"{type_names.get(device_type, 'Thiết bị')} ({suffix})"

    def _get_demo_devices(self) -> List[BatteryDevice]:
        """Return simulated devices for testing."""
        return [
            BatteryDevice(
                id="demo_mouse_1",
                name="Logitech MX Master 3S",
                device_type="mouse",
                percentage=88,
                is_charging=False,
                state="discharging",
                model="MX Master 3S",
                connected=True,
                is_demo=True
            ),
            BatteryDevice(
                id="demo_mouse_2",
                name="Razer DeathAdder V3 Pro",
                device_type="mouse",
                percentage=42,
                is_charging=False,
                state="discharging",
                model="DeathAdder V3 Pro",
                connected=True,
                is_demo=True
            ),
            BatteryDevice(
                id="demo_keyboard_1",
                name="Keychron K2 Pro",
                device_type="keyboard",
                percentage=95,
                is_charging=True,
                state="charging",
                model="K2 Pro",
                connected=True,
                is_demo=True
            ),
            BatteryDevice(
                id="demo_headphones_1",
                name="Sony WH-1000XM5",
                device_type="headphones",
                percentage=67,
                is_charging=False,
                state="discharging",
                model="WH-1000XM5",
                connected=True,
                is_demo=True
            ),
            BatteryDevice(
                id="demo_speaker_1",
                name="JBL Charge 5",
                device_type="speaker",
                percentage=15,
                is_charging=False,
                state="discharging",
                model="Charge 5",
                connected=True,
                is_demo=True
            )
        ]

    @staticmethod
    def assign_duplicate_indices(devices: List[BatteryDevice]) -> None:
        """
        Group devices by type. If a type has multiple devices,
        assign sequential indices 1, 2, 3... to duplicate_index.
        If only 1 device of that type, duplicate_index is set to None.
        """
        type_groups: Dict[str, List[BatteryDevice]] = {}
        for dev in devices:
            type_groups.setdefault(dev.device_type, []).append(dev)

        for dev_type, group in type_groups.items():
            if len(group) > 1:
                sorted_group = sorted(group, key=lambda d: (d.name, d.id))
                for index, dev in enumerate(sorted_group, start=1):
                    dev.duplicate_index = index
            else:
                for dev in group:
                    dev.duplicate_index = None
