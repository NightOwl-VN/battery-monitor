# Battery Monitor for Ubuntu Taskbar 🔋

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Platform: Ubuntu](https://img.shields.io/badge/platform-Ubuntu%20Linux-orange.svg)](https://ubuntu.com/)
[![Version: 1.1.0](https://img.shields.io/badge/version-1.1.0-emerald.svg)](pyproject.toml)

[**English**](#-english) • [**Tiếng Việt**](#-tiếng-việt)

---

## 🇬🇧 English

A lightweight, modern open-source Linux utility that displays the battery percentage (%) and status of connected peripheral devices directly on the right side of the Ubuntu taskbar (system tray).

### ✨ Key Features

1. **Direct Taskbar / System Tray Indicators**:
   - Each selected peripheral gets its own dedicated system tray icon on the Ubuntu top bar displaying real-time battery percentage (e.g. `85%`).
   - Semantic battery color indicators:
     - 🟢 **Emerald Green**: Healthy battery (≥ 50%)
     - 🟡 **Amber Yellow**: Moderate battery (20% – 49%)
     - 🔴 **Vivid Red**: Low battery (< 20%)
     - ⚡ **Cyan Bolt**: Actively charging
2. **Dedicated Vector Icons for Every Peripheral**:
   - 🖱️ **Mouse**
   - ⌨️ **Keyboard**
   - 🎧 **Headphones / Headset**
   - 🔊 **Speaker**
   - 🎮 **Gamepad / Controller**
   - ✏️ **Stylus / Pen**
   - 💻 **Laptop Battery** *(optional)*
3. **Automatic Duplicate Index Badges (`1, 2, 3`)**:
   - When multiple devices of the same type are connected (e.g., two mice or two speakers), a crisp numeric badge (`1`, `2`, `3`) is rendered directly onto the icon so you can distinguish between them at a glance.
4. **Real-time Reactive Device Lifecycle**:
   - Powered by D-Bus signals from **UPower** and **BlueZ Bluetooth**: automatically updates when devices connect, disconnect, or reconnect with zero manual refresh required.
   - Non-flickering in-place UI updates preserve scroll position and switch states.
5. **Per-Device Taskbar Toggle Switches**:
   - Choose exactly which peripherals should appear on the taskbar. Preferences are preserved across reconnections.
6. **Autostart With System**:
   - Toggle autostart on system boot directly from the UI toolbar.
7. **Bilingual Support (English & Vietnamese)**:
   - Live one-click language switcher (`🌐 EN` / `🌐 VI`) without restarting the application.

---

### 🚀 Installation & Quick Start

#### Method 1: Install Debian Native Package (`.deb`) — Recommended
```bash
sudo dpkg -i dist/battery-monitor_1.1.0_all.deb
```
> *Upgrades cleanly over any previous installation, stopping older running instances automatically.*

#### Method 2: Zero-Root Portable Installation
```bash
tar -xzf dist/battery-monitor-1.1.0-linux.tar.gz -C /tmp/
/tmp/battery-monitor-1.1.0-linux/install.sh
```

#### Method 3: Run Directly From Source
```bash
# Install system dependencies
sudo apt-get install python3-pyqt5 python3-dbus python3-gi

# Run application
./run.sh
# or:
python3 app.py
```

#### Command-Line Options
- Start minimized to taskbar (used for autostart):
  ```bash
  ./run.sh --minimized
  ```
- Run with simulated test devices (Demo mode):
  ```bash
  ./run.sh --demo
  ```

---

### 📦 Build & Packaging Commands

The project includes build automation via `./build.sh` and `Makefile`:

```bash
# Run tests and build all packages (.deb and .tar.gz)
make build
# or:
./build.sh

# Build Debian package only
make deb

# Build portable tarball only
make portable

# Clean build staging artifacts
make clean
```

Package outputs are stored in `dist/`:
- `dist/battery-monitor_1.1.0_all.deb`: Native Debian/Ubuntu package.
- `dist/battery-monitor-1.1.0-linux.tar.gz`: Portable bundle with standalone `install.sh` / `uninstall.sh`.

---

### 🛠️ Architecture & Directory Structure

```
monitor_device_battery/
├── app.py                      # Application entry point & lifecycle loop
├── build.sh                    # Master test & build automation pipeline
├── Makefile                    # Make targets (build, deb, portable, test, clean)
├── run.sh                      # Shell launch helper
├── battery-monitor.desktop     # Desktop application entry
├── scripts/
│   ├── build-deb.sh            # Debian package staging & packaging script
│   └── build-portable.sh       # Portable archive assembler script
├── assets/
│   └── app_icon.png            # High-resolution application icon
├── battery_monitor/
│   ├── __init__.py             # Package version definition
│   ├── config.py               # JSON configuration manager (~/.config/monitor_device_battery/)
│   ├── device.py               # BatteryDevice data model & device classification
│   ├── detector.py             # Hardware discovery via UPower, BlueZ DBus & sysfs
│   ├── icon_generator.py       # Vector icon synthesis & badge drawing with QPainter
│   ├── tray_manager.py         # Multi-device QSystemTrayIcon manager
│   ├── autostart.py            # Desktop autostart entry manager
│   ├── i18n.py                 # Multi-language dictionary (English & Vietnamese)
│   └── ui/
│       ├── styles.py           # Dark QSS styles with rem typography preprocessor
│       ├── toggle_switch.py    # Custom animated toggle switch widget
│       ├── device_card.py      # Individual peripheral status & toggle card
│       └── main_window.py      # Frameless dashboard main window
└── tests/                      # Automated unit test suite (16 tests, 100% PASS)
    ├── test_detector.py
    ├── test_icons.py
    ├── test_config.py
    ├── test_i18n.py
    └── test_ui.py
```

---

### 🧪 Automated Testing

Execute the test suite across all modules:
```bash
make test
# or:
python3 -m unittest discover -s tests -v
```

---

### 📄 License & Contributing

- **License**: Released under the [MIT License](LICENSE).
- **Contributing**: Contributions, bug reports, and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

---

## 🇻🇳 Tiếng Việt

Ứng dụng mã nguồn mở nhỏ gọn hiển thị phần trăm pin (%) và trạng thái của các thiết bị ngoại vi kết nối trực tiếp trên góc phải thanh taskbar (khay hệ thống) của Ubuntu.

### ✨ Tính Năng Nổi Bật

1. **Hiển thị trực tiếp trên Taskbar (Khay hệ thống)**:
   - Mỗi thiết bị được chọn sẽ có biểu tượng riêng trên thanh taskbar của Ubuntu kèm chỉ số pin chính xác (ví dụ: `85%`).
   - Màu sắc trạng thái trực quan theo mức năng lượng:
     - 🟢 **Xanh lá**: Pin khỏe (≥ 50%)
     - 🟡 **Vàng cam**: Pin trung bình (20% – 49%)
     - 🔴 **Đỏ**: Pin yếu (< 20%)
     - ⚡ **Xanh lam (Cyan)**: Đang cắm sạc
2. **Hệ thống Icon Vector sắc nét cho từng loại thiết bị**:
   - 🖱️ **Chuột (Mouse)**
   - ⌨️ **Bàn phím (Keyboard)**
   - 🎧 **Tai nghe (Headphones / Headset)**
   - 🔊 **Loa (Speaker)**
   - 🎮 **Tay cầm chơi game (Gamepad / Controller)**
   - ✏️ **Bút cảm ứng (Stylus / Pen)**
   - 💻 **Pin máy tính (Laptop Battery - tùy chọn bật/tắt)**
3. **Tự động đánh số phân biệt `1, 2, 3` khi có nhiều thiết bị cùng loại**:
   - Khi kết nối từ 2 thiết bị cùng loại (ví dụ: 2 chuột hoặc 2 loa), icon trên taskbar tự động gắn huy hiệu số (`1`, `2`, `3`) sắc nét giúp nhận diện tức thì.
4. **Phản hồi thời gian thực qua D-Bus**:
   - Lắng nghe tín hiệu sự kiện từ **UPower** và **BlueZ Bluetooth**: tự động cập nhật ngay khi thiết bị kết nối, ngắt kết nối hoặc kết nối lại mà không cần bấm Refresh thủ công.
   - Cơ chế cập nhật tại chỗ (in-place) loại bỏ hiện tượng nháy giao diện hay giật chuyển công tắc.
5. **Công tắc chọn thiết bị hiển thị**:
   - Cho phép bật/tắt hiển thị từng thiết bị lên taskbar theo ý muốn. Cài đặt được lưu tự động khi kết nối lại.
6. **Khởi động cùng máy tính**:
   - Bật/tắt chế độ tự khởi động khi mở máy tính trực tiếp từ thanh công cụ giao diện.
7. **Đa ngôn ngữ Tiếng Anh & Tiếng Việt**:
   - Nút chuyển nhanh ngôn ngữ (`🌐 EN` / `🌐 VI`) hiển thị đúng ngôn ngữ đang kích hoạt.

---

### 🚀 Hướng Dẫn Cài Đặt & Sử Dụng

#### Cách 1: Cài đặt gói Debian Native (`.deb`) — Khuyên dùng
```bash
sudo dpkg -i dist/battery-monitor_1.1.0_all.deb
```
> *Tự động nâng cấp ghi đè sạch sẽ nếu đã cài đặt phiên bản trước đó.*

#### Cách 2: Cài đặt gói di động Portable (Không cần quyền root)
```bash
tar -xzf dist/battery-monitor-1.1.0-linux.tar.gz -C /tmp/
/tmp/battery-monitor-1.1.0-linux/install.sh
```

#### Cách 3: Chạy trực tiếp từ mã nguồn
```bash
# Cài đặt thư viện phụ thuộc
sudo apt-get install python3-pyqt5 python3-dbus python3-gi

# Khởi chạy ứng dụng
./run.sh
# hoặc:
python3 app.py
```

#### Tùy chọn dòng lệnh (CLI Options)
- Chạy ẩn dưới taskbar ngay từ đầu (dùng cho autostart):
  ```bash
  ./run.sh --minimized
  ```
- Chạy với các thiết bị giả lập để thử nghiệm (Demo mode):
  ```bash
  ./run.sh --demo
  ```

---

### 📦 Lệnh Build & Đóng Gói

Dự án hỗ trợ build tự động thông qua `./build.sh` và `Makefile`:

```bash
# Chạy kiểm thử và build toàn bộ gói (.deb và .tar.gz)
make build
# hoặc:
./build.sh

# Build riêng gói Debian (.deb)
make deb

# Build riêng gói Portable (.tar.gz)
make portable

# Dọn dẹp thư mục build tạm
make clean
```

File sau khi đóng gói được lưu trong thư mục `dist/`:
- `dist/battery-monitor_1.1.0_all.deb`: Gói cài đặt chuẩn Debian/Ubuntu native.
- `dist/battery-monitor-1.1.0-linux.tar.gz`: Gói di động Portable có sẵn script `install.sh` / `uninstall.sh`.

---

### 🧪 Chạy Kiểm Thử Tự Động (Unit Tests)

Chạy toàn bộ 16 bài kiểm thử tự động:
```bash
make test
# hoặc:
python3 -m unittest discover -s tests -v
```

---

### 📄 Giấy Phép & Đóng Góp

- **Giấy phép**: Phát hành theo giấy phép mã nguồn mở [MIT License](LICENSE).
- **Đóng góp**: Hoan nghênh mọi đóng góp, báo lỗi và tính năng mới qua Pull Request hoặc Issues theo hướng dẫn tại [CONTRIBUTING.md](CONTRIBUTING.md).
