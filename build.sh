#!/usr/bin/env bash
set -euo pipefail

# Battery Monitor Master Build Script
# Usage:
#   ./build.sh          -> Run tests and build all distribution packages (.deb & .tar.gz)
#   ./build.sh --deb    -> Build only .deb package
#   ./build.sh --portable -> Build only portable .tar.gz bundle
#   ./build.sh --no-test -> Skip tests

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

DO_TEST=true
BUILD_DEB=true
BUILD_PORTABLE=true

for arg in "$@"; do
    case "$arg" in
        --no-test)
            DO_TEST=false
            ;;
        --deb)
            BUILD_PORTABLE=false
            ;;
        --portable)
            BUILD_DEB=false
            ;;
        -h|--help)
            echo "Usage: ./build.sh [OPTIONS]"
            echo "Options:"
            echo "  --deb        Build only Debian (.deb) package"
            echo "  --portable   Build only portable (.tar.gz) bundle"
            echo "  --no-test    Skip running unit test suite"
            echo "  -h, --help   Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $arg" >&2
            exit 1
            ;;
    esac
done

echo "=========================================================="
echo "          BATTERY MONITOR - BUILD PIPELINE                "
echo "=========================================================="

if [[ "$DO_TEST" = true ]]; then
    echo "==> Running automated test suite..."
    python3 -m unittest discover -s tests -v
    echo "==> All tests PASSED successfully."
fi

mkdir -p dist

if [[ "$BUILD_DEB" = true ]]; then
    echo ""
    chmod +x "${SCRIPT_DIR}/scripts/build-deb.sh"
    "${SCRIPT_DIR}/scripts/build-deb.sh"
fi

if [[ "$BUILD_PORTABLE" = true ]]; then
    echo ""
    chmod +x "${SCRIPT_DIR}/scripts/build-portable.sh"
    "${SCRIPT_DIR}/scripts/build-portable.sh"
fi

echo ""
echo "=========================================================="
echo "                 BUILD FINISHED SUCCESSFULLY!             "
echo "=========================================================="
echo "Artifacts generated in dist/:"
ls -lh dist/
echo ""
