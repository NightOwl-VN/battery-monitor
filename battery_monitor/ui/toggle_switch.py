"""
Modern animated toggle switch widget for PyQt5.
Provides a sleek, responsive UI toggle similar to modern OS switches.
"""

from PyQt5.QtWidgets import QAbstractButton
from PyQt5.QtGui import QPainter, QColor, QBrush, QPen
from PyQt5.QtCore import Qt, QRectF, QPropertyAnimation, pyqtProperty, QEasingCurve


class AnimatedToggle(QAbstractButton):
    """Custom sleek animated toggle switch widget."""

    def __init__(
        self,
        parent=None,
        track_radius: float = 11.0,
        thumb_radius: float = 9.0,
        active_color: str = "#6366f1",
        inactive_color: str = "#313244",
        thumb_color: str = "#ffffff"
    ):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)

        self._track_radius = track_radius
        self._thumb_radius = thumb_radius
        self._active_color = QColor(active_color)
        self._inactive_color = QColor(inactive_color)
        self._thumb_color = QColor(thumb_color)

        self._width = int(track_radius * 2 * 2.0)   # ~44px
        self._height = int(track_radius * 2)         # ~22px
        self.setFixedSize(self._width, self._height)

        # Thumb position ratio (0.0 = left/off, 1.0 = right/on)
        self._thumb_position = 1.0 if self.isChecked() else 0.0

        self._animation = QPropertyAnimation(self, b"thumb_position", self)
        self._animation.setDuration(160)
        self._animation.setEasingCurve(QEasingCurve.InOutQuad)

        self._animate = True
        self.toggled.connect(self._handle_toggle)

    @pyqtProperty(float)
    def thumb_position(self) -> float:
        return self._thumb_position

    @thumb_position.setter
    def thumb_position(self, pos: float) -> None:
        self._thumb_position = pos
        self.update()

    def _handle_toggle(self, checked: bool) -> None:
        if not getattr(self, "_animate", True):
            return
        self._animation.stop()
        self._animation.setStartValue(self._thumb_position)
        self._animation.setEndValue(1.0 if checked else 0.0)
        self._animation.start()

    def setChecked(self, checked: bool) -> None:
        """Set check state programmatically without triggering animation flickers."""
        self._animate = False
        try:
            super().setChecked(checked)
        finally:
            self._animate = True
        self._animation.stop()
        self._thumb_position = 1.0 if checked else 0.0
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Interpolate track background color
        r = int(self._inactive_color.red() + (self._active_color.red() - self._inactive_color.red()) * self._thumb_position)
        g = int(self._inactive_color.green() + (self._active_color.green() - self._inactive_color.green()) * self._thumb_position)
        b = int(self._inactive_color.blue() + (self._active_color.blue() - self._inactive_color.blue()) * self._thumb_position)
        current_bg = QColor(r, g, b)

        # Draw rounded track
        track_rect = QRectF(0, 0, w, h)
        painter.setBrush(QBrush(current_bg))
        painter.setPen(QPen(QColor(255, 255, 255, 20), 1.0))
        painter.drawRoundedRect(track_rect, self._track_radius, self._track_radius)

        # Calculate thumb center position
        padding = self._track_radius - self._thumb_radius
        min_x = padding + self._thumb_radius
        max_x = w - padding - self._thumb_radius
        current_x = min_x + (max_x - min_x) * self._thumb_position
        center_y = h / 2.0

        # Draw thumb circle
        thumb_rect = QRectF(
            current_x - self._thumb_radius,
            center_y - self._thumb_radius,
            self._thumb_radius * 2,
            self._thumb_radius * 2
        )
        painter.setBrush(QBrush(self._thumb_color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(thumb_rect)

        painter.end()
