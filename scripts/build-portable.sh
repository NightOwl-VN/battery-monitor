#!/usr/bin/env bash
set -euo pipefail

# Builds a zero-root portable .tar.gz bundle for Battery Monitor.
# Output: dist/battery-monitor-<version>-linux.tar.gz

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${PROJECT_ROOT}"

APP_NAME="battery-monitor"
VERSION="1.1.0"
BUNDLE_NAME="${APP_NAME}-${VERSION}-linux"

STAGE_ROOT="${PROJECT_ROOT}/build/portable-stage"
BUNDLE_DIR="${STAGE_ROOT}/${BUNDLE_NAME}"
DIST_DIR="${PROJECT_ROOT}/dist"

rm -rf "${BUNDLE_DIR}"
mkdir -p "${BUNDLE_DIR}/${APP_NAME}/battery_monitor" \
         "${BUNDLE_DIR}/assets" \
         "${DIST_DIR}"

echo "==> [1/3] Assembling portable bundle files..."
cp -r "${PROJECT_ROOT}/battery_monitor"/* "${BUNDLE_DIR}/${APP_NAME}/battery_monitor/"
cp "${PROJECT_ROOT}/app.py" "${BUNDLE_DIR}/${APP_NAME}/app.py"
chmod 0755 "${BUNDLE_DIR}/${APP_NAME}/app.py"

if [[ -f "${PROJECT_ROOT}/assets/app_icon.png" ]]; then
    cp "${PROJECT_ROOT}/assets/app_icon.png" "${BUNDLE_DIR}/assets/app_icon.png"
fi

if [[ -f "${PROJECT_ROOT}/README.md" ]]; then
    cp "${PROJECT_ROOT}/README.md" "${BUNDLE_DIR}/"
fi

# Create portable user-level install.sh
cat > "${BUNDLE_DIR}/install.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

# Installs Battery Monitor locally to ~/.local without requiring root permissions
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${HOME}/.local/lib/battery-monitor"
BIN_DIR="${HOME}/.local/bin"
DESKTOP_DIR="${HOME}/.local/share/applications"
ICON_DIR="${HOME}/.local/share/icons/hicolor/256x256/apps"

mkdir -p "${APP_DIR}" "${BIN_DIR}" "${DESKTOP_DIR}" "${ICON_DIR}"

echo "==> Terminating existing running instances if any..."
pkill -f "${APP_DIR}/app.py" 2>/dev/null || true
pkill -f "${BIN_DIR}/battery-monitor" 2>/dev/null || true
sleep 0.3

echo "==> Overwriting application files at ${APP_DIR}..."
rm -rf "${APP_DIR}"
mkdir -p "${APP_DIR}"
cp -r "${DIR}/battery-monitor"/* "${APP_DIR}/"

if [[ -f "${DIR}/assets/app_icon.png" ]]; then
    install -m 0644 "${DIR}/assets/app_icon.png" "${ICON_DIR}/battery-monitor.png"
fi

echo "==> Creating launcher at ${BIN_DIR}/battery-monitor..."
cat > "${BIN_DIR}/battery-monitor" <<WRAPPER
#!/usr/bin/env bash
export QT_QPA_PLATFORM="\${QT_QPA_PLATFORM:-xcb}"
exec /usr/bin/python3 "${APP_DIR}/app.py" "\$@"
WRAPPER
chmod 0755 "${BIN_DIR}/battery-monitor"

echo "==> Creating desktop entry at ${DESKTOP_DIR}/battery-monitor.desktop..."
cat > "${DESKTOP_DIR}/battery-monitor.desktop" <<ENTRY
[Desktop Entry]
Version=1.0
Type=Application
Name=Battery Monitor
GenericName=Device Battery Monitor
Comment=Hiển thị % pin các thiết bị ngoại vi trên thanh taskbar Ubuntu
Exec=${BIN_DIR}/battery-monitor %u
Icon=battery-monitor
Terminal=false
Categories=Utility;HardwareSettings;Settings;
StartupNotify=false
X-GNOME-Autostart-enabled=true
ENTRY
chmod 0644 "${DESKTOP_DIR}/battery-monitor.desktop"

# Refresh desktop database
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "${DESKTOP_DIR}" || true
fi

echo "==> Installation complete! You can run 'battery-monitor' or find it in your application menu."
EOF
chmod 0755 "${BUNDLE_DIR}/install.sh"

# Create portable user-level uninstall.sh
cat > "${BUNDLE_DIR}/uninstall.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

echo "==> Uninstalling Battery Monitor..."
rm -rf "${HOME}/.local/lib/battery-monitor"
rm -f "${HOME}/.local/bin/battery-monitor"
rm -f "${HOME}/.local/share/applications/battery-monitor.desktop"
rm -f "${HOME}/.local/share/icons/hicolor/256x256/apps/battery-monitor.png"
rm -f "${HOME}/.config/autostart/battery-monitor.desktop"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "${HOME}/.local/share/applications" || true
fi

echo "==> Uninstalled successfully."
EOF
chmod 0755 "${BUNDLE_DIR}/uninstall.sh"

echo "==> [2/3] Compressing portable archive..."
ARCHIVE_PATH="${DIST_DIR}/${BUNDLE_NAME}.tar.gz"
tar -czf "${ARCHIVE_PATH}" -C "${STAGE_ROOT}" "${BUNDLE_NAME}"

echo "==> [3/3] SUCCESS: Built portable bundle at: ${ARCHIVE_PATH}"
