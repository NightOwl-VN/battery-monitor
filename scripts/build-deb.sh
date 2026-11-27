#!/usr/bin/env bash
set -euo pipefail

# Builds an Ubuntu native .deb package for Battery Monitor.
# Output: dist/battery-monitor_<version>_all.deb

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${PROJECT_ROOT}"

APP_NAME="battery-monitor"
VERSION="1.1.0"
ARCH="all"

echo "==> [1/3] Preparing staging directory for ${APP_NAME} v${VERSION}..."
STAGE_DIR="${PROJECT_ROOT}/build/deb-stage/${APP_NAME}_${VERSION}_${ARCH}"
DIST_DIR="${PROJECT_ROOT}/dist"
rm -rf "${STAGE_DIR}"
mkdir -p "${STAGE_DIR}/DEBIAN" \
         "${STAGE_DIR}/usr/lib/${APP_NAME}/battery_monitor" \
         "${STAGE_DIR}/usr/bin" \
         "${STAGE_DIR}/usr/share/applications" \
         "${STAGE_DIR}/usr/share/icons/hicolor/256x256/apps" \
         "${STAGE_DIR}/usr/share/doc/${APP_NAME}" \
         "${DIST_DIR}"

echo "==> [2/3] Installing application files and metadata..."
# Copy application source files
cp -r "${PROJECT_ROOT}/battery_monitor"/* "${STAGE_DIR}/usr/lib/${APP_NAME}/battery_monitor/"
cp "${PROJECT_ROOT}/app.py" "${STAGE_DIR}/usr/lib/${APP_NAME}/app.py"
chmod 0755 "${STAGE_DIR}/usr/lib/${APP_NAME}/app.py"

# Create launcher wrapper in /usr/bin
cat > "${STAGE_DIR}/usr/bin/${APP_NAME}" <<'EOF'
#!/usr/bin/env bash
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
exec /usr/bin/python3 /usr/lib/battery-monitor/app.py "$@"
EOF
chmod 0755 "${STAGE_DIR}/usr/bin/${APP_NAME}"

# Install desktop entry
cat > "${STAGE_DIR}/usr/share/applications/${APP_NAME}.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Battery Monitor
GenericName=Device Battery Monitor
Comment=Hiển thị % pin các thiết bị ngoại vi trên thanh taskbar Ubuntu
Exec=${APP_NAME} %u
Icon=${APP_NAME}
Terminal=false
Categories=Utility;HardwareSettings;Settings;
StartupNotify=false
X-GNOME-Autostart-enabled=true
EOF
chmod 0644 "${STAGE_DIR}/usr/share/applications/${APP_NAME}.desktop"

# Install icon
if [[ -f "${PROJECT_ROOT}/assets/app_icon.png" ]]; then
    install -m 0644 "${PROJECT_ROOT}/assets/app_icon.png" \
        "${STAGE_DIR}/usr/share/icons/hicolor/256x256/apps/${APP_NAME}.png"
fi

# Install documentation
if [[ -f "${PROJECT_ROOT}/README.md" ]]; then
    install -m 0644 "${PROJECT_ROOT}/README.md" "${STAGE_DIR}/usr/share/doc/${APP_NAME}/README.md"
fi

INSTALLED_KB="$(du -sk "${STAGE_DIR}/usr" | awk '{print $1}')"

# Generate DEBIAN/control file
cat > "${STAGE_DIR}/DEBIAN/control" <<EOF
Package: ${APP_NAME}
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: ${ARCH}
Installed-Size: ${INSTALLED_KB}
Depends: python3 (>= 3.8), python3-pyqt5, python3-dbus, python3-gi
Replaces: ${APP_NAME}
Provides: ${APP_NAME}
Conflicts: ${APP_NAME} (<< ${VERSION})
Maintainer: Antigravity <support@antigravity.dev>
Description: Peripheral battery level monitor for Ubuntu taskbar
 Displays battery percentage of connected peripheral devices (mouse, keyboard,
 headphones, speakers) directly on the Ubuntu top bar / system tray.
EOF

# Pre-install script: stop running instances to allow clean overwrite
cat > "${STAGE_DIR}/DEBIAN/preinst" <<'EOF'
#!/bin/sh
set -e
# Gracefully stop running instances before file overwrite
pkill -f "/usr/lib/battery-monitor/app.py" 2>/dev/null || true
pkill -f "/usr/bin/battery-monitor" 2>/dev/null || true
exit 0
EOF
chmod 0755 "${STAGE_DIR}/DEBIAN/preinst"

# Post-install script: set executable permissions and refresh desktop database
cat > "${STAGE_DIR}/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
chmod 0755 /usr/bin/battery-monitor 2>/dev/null || true
chmod 0755 /usr/lib/battery-monitor/app.py 2>/dev/null || true
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/share/applications || true
fi
exit 0
EOF
chmod 0755 "${STAGE_DIR}/DEBIAN/postinst"

echo "==> [3/3] Building .deb package..."
DEB_PACKAGE="${DIST_DIR}/${APP_NAME}_${VERSION}_${ARCH}.deb"
dpkg-deb --build --root-owner-group "${STAGE_DIR}" "${DEB_PACKAGE}"

echo "==> SUCCESS: Built Debian package at: ${DEB_PACKAGE}"
