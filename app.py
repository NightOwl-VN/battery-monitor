#!/usr/bin/env python3
"""
Battery Monitor for Ubuntu Taskbar.
Displays battery percentage of connected devices on the right side of the Ubuntu taskbar
with modern UI, duplicate badges (#1, #2, #3), device selection, and autostart support.
"""

import sys
import os
import signal
import argparse
from pathlib import Path

# Ensure package directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

from battery_monitor.config import ConfigManager
from battery_monitor.detector import DeviceDetector
from battery_monitor.autostart import AutostartManager
from battery_monitor.tray_manager import TrayManager
from battery_monitor.ui.main_window import MainWindow


def main() -> int:
    """Main application lifecycle entry point."""
    # Ensure XCB backend is preferred on Linux when DISPLAY is available for reliable frameless dragging
    if "QT_QPA_PLATFORM" not in os.environ and os.environ.get("DISPLAY"):
        os.environ["QT_QPA_PLATFORM"] = "xcb"

    parser = argparse.ArgumentParser(description="Battery Monitor for Ubuntu Taskbar")
    parser.add_argument("--minimized", action="store_true", help="Start minimized to system tray")
    parser.add_argument("--demo", action="store_true", help="Start with demo devices enabled")
    args = parser.parse_args()

    # Enable High DPI scaling for crisp rendering on high-resolution displays
    from PyQt5.QtCore import Qt
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    # Initialize Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("Battery Monitor")
    app.setOrganizationName("Antigravity")
    app.setQuitOnLastWindowClosed(False)  # Keep running in system tray

    # Handle POSIX signals gracefully
    signal.signal(signal.SIGINT, lambda *args: app.quit())
    signal.signal(signal.SIGTERM, lambda *args: app.quit())

    # Heartbeat timer for Python signal processing
    sig_timer = QTimer()
    sig_timer.start(500)
    sig_timer.timeout.connect(lambda: None)

    # Core managers
    config_mgr = ConfigManager()
    if args.demo:
        config_mgr.demo_mode = True
    else:
        config_mgr.demo_mode = False

    autostart_mgr = AutostartManager(app_entry_script=BASE_DIR / "app.py")
    detector = DeviceDetector(demo_mode=config_mgr.demo_mode)
    tray_mgr = TrayManager(autostart_mgr=autostart_mgr)

    # Create main UI window
    window = MainWindow(
        config_mgr=config_mgr,
        detector=detector,
        tray_mgr=tray_mgr,
        autostart_mgr=autostart_mgr
    )

    # Wire quit request from tray
    tray_mgr.request_quit.connect(app.quit)

    # Periodic background scan timer (fast 3s fallback alongside real-time D-Bus signals)
    interval_ms = 3000
    poll_timer = QTimer()
    poll_timer.setInterval(interval_ms)
    poll_timer.timeout.connect(window.refresh_devices)
    poll_timer.start()

    # Display window unless launched minimized
    if not args.minimized:
        window.show()

    exit_code = app.exec_()

    # Cleanup tray icons before exiting
    tray_mgr.cleanup()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
