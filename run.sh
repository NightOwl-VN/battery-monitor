#!/usr/bin/env bash
# Quick launcher for Battery Monitor
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
exec /usr/bin/python3 "$DIR/app.py" "$@"
