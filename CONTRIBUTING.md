# Contributing to Battery Monitor

Thank you for your interest in contributing to Battery Monitor!

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/NightOwl-VN/battery-monitor.git
   cd battery-monitor
   ```

2. Ensure system dependencies are installed:
   ```bash
   sudo apt update
   sudo apt install python3 python3-pyqt5 python3-dbus python3-gi
   ```

3. Run unit test suite:
   ```bash
   python3 -m unittest discover -s tests -v
   ```

## Pull Request Guidelines

- Ensure all existing unit tests pass before submitting.
- Follow PEP 8 guidelines for Python code style.
- Keep comments and docstrings in English.
- Avoid introducing hardcoded local system paths.
