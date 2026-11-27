"""
Icon generator using QPainter to dynamically render crisp, high-DPI taskbar
tray icons matching Ubuntu system icons in size, boldness, and proportions.
Full 1:1 coverage (85-95% of canvas height/width) ensures icons are NEVER tiny.
Includes modern cyber-glass app logo with circular energy gauge.
"""

from typing import Optional
from PyQt5.QtGui import (
    QIcon, QPixmap, QPainter, QPainterPath, QColor, QFont, QPen, QBrush, QLinearGradient
)
from PyQt5.QtCore import Qt, QRectF, QPointF

from .device import BatteryDevice


class IconGenerator:
    """Generates full-sized taskbar and UI icons for battery-powered devices."""

    # Semantic color palette
    COLOR_FG = QColor("#ffffff")
    COLOR_BADGE_BG = QColor("#6366f1")  # Vibrant indigo badge for duplicate numbers
    COLOR_BADGE_FG = QColor("#ffffff")
    COLOR_CHARGING = QColor("#06b6d4")  # Cyan for charging
    COLOR_HIGH = QColor("#22c55e")      # Vibrant green >= 50%
    COLOR_MEDIUM = QColor("#f59e0b")    # Amber 20-49%
    COLOR_LOW = QColor("#ef4444")       # Red < 20%

    @classmethod
    def get_battery_color(cls, percentage: int, is_charging: bool = False) -> QColor:
        """Return semantic color based on battery level and charging state."""
        if is_charging:
            return cls.COLOR_CHARGING
        if percentage >= 50:
            return cls.COLOR_HIGH
        if percentage >= 20:
            return cls.COLOR_MEDIUM
        return cls.COLOR_LOW

    @classmethod
    def create_tray_pixmap(
        cls,
        device: BatteryDevice,
        style: str = "system",
        scale: float = 2.0
    ) -> QPixmap:
        """Create high-DPI QPixmap for system tray indicator."""
        if style == "percent_badge":
            return cls._draw_percent_badge_pixmap(device, scale=scale)
        elif style == "stacked":
            return cls._draw_stacked_pixmap(device, scale=scale)
        else:  # default "system" (large, matching system icons)
            return cls._draw_system_sized_pixmap(device, scale=scale)

    @classmethod
    def create_tray_icon(
        cls,
        device: BatteryDevice,
        style: str = "system",
        scale: float = 2.0
    ) -> QIcon:
        """Create a crisp QIcon for QSystemTrayIcon."""
        pixmap = cls.create_tray_pixmap(device, style=style, scale=scale)
        return QIcon(pixmap)

    @classmethod
    def _draw_system_sized_pixmap(cls, device: BatteryDevice, scale: float = 2.0) -> QPixmap:
        """
        Large, system-matching icon:
        Canvas is 24x24 pt -> 48x48 px at scale 2.0.
        Device vector fills 85%-95% of the canvas so it matches other Ubuntu panel icons!
        Color reflects battery level, with a battery gauge indicator and duplicate badge (1, 2, 3).
        """
        size = 24
        w = int(size * scale)
        h = int(size * scale)

        pixmap = QPixmap(w, h)
        pixmap.fill(Qt.transparent)
        pixmap.setDevicePixelRatio(scale)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.TextAntialiasing)

        bat_color = cls.get_battery_color(device.percentage, device.is_charging)

        # Draw full-sized device vector
        cls._draw_large_device_vector(painter, size, device, bat_color)

        # Duplicate number badge (1, 2, 3) at top-right
        if device.duplicate_index is not None:
            badge_d = 9.5
            bx = size - badge_d + 0.5
            by = 0.5
            badge_rect = QRectF(bx, by, badge_d, badge_d)
            painter.setBrush(QBrush(cls.COLOR_BADGE_BG))
            painter.setPen(QPen(QColor("#11111b"), 1.2))
            painter.drawEllipse(badge_rect)

            painter.setPen(cls.COLOR_BADGE_FG)
            badge_font = QFont("Sans", 6, QFont.Bold)
            painter.setFont(badge_font)
            painter.drawText(badge_rect, Qt.AlignCenter, str(device.duplicate_index))

        # Charging lightning bolt
        if device.is_charging:
            cls._draw_charging_bolt(painter, size)

        painter.end()
        return pixmap

    @classmethod
    def _draw_large_device_vector(
        cls,
        painter: QPainter,
        size: int,
        device: BatteryDevice,
        color: QColor
    ) -> None:
        """Draw full-sized device vector occupying almost the entire canvas."""
        pen = QPen(color, 2.0)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)

        d_type = device.device_type
        pct = device.percentage

        if d_type == "mouse":
            # Mouse body: width 13.5, height 20.0, centered
            mx, my = 5.25, 2.0
            mw, mh = 13.5, 20.0
            painter.drawRoundedRect(QRectF(mx, my, mw, mh), 6.5, 6.5)
            # Scroll wheel
            painter.drawLine(QPointF(mx + mw / 2, my + 3.0), QPointF(mx + mw / 2, my + 7.5))
            # Battery gauge fill inside base of mouse
            fill_ratio = max(0.1, min(1.0, pct / 100.0))
            gauge_w = 9.0 * fill_ratio
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(QRectF(mx + (mw - 9.0) / 2, my + mh - 4.5, gauge_w, 2.5), 1.0, 1.0)

        elif d_type == "keyboard":
            # Keyboard body: width 21.0, height 15.0
            kx, ky = 1.5, 4.5
            kw, kh = 21.0, 15.0
            painter.drawRoundedRect(QRectF(kx, ky, kw, kh), 3.0, 3.0)
            # Keys grid
            pen_inner = QPen(color, 1.4)
            painter.setPen(pen_inner)
            painter.drawPoint(QPointF(kx + kw * 0.25, ky + 4.5))
            painter.drawPoint(QPointF(kx + kw * 0.5, ky + 4.5))
            painter.drawPoint(QPointF(kx + kw * 0.75, ky + 4.5))
            # Spacebar / gauge
            fill_ratio = max(0.1, min(1.0, pct / 100.0))
            bar_w = 11.0 * fill_ratio
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(QRectF(kx + (kw - 11.0) / 2, ky + 9.5, bar_w, 2.5), 1.0, 1.0)

        elif d_type in ("headphones", "headset"):
            # Headphones: width 20.0, height 20.0
            hx, hy = 2.0, 2.0
            hw, hh = 20.0, 20.0
            path = QPainterPath()
            path.arcMoveTo(QRectF(hx + 1.5, hy, hw - 3.0, 14.0), 0)
            path.arcTo(QRectF(hx + 1.5, hy, hw - 3.0, 14.0), 0, 180)
            painter.drawPath(path)
            # Earcups
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(QRectF(hx, hy + 8.5, 4.0, 9.5), 2.0, 2.0)
            painter.drawRoundedRect(QRectF(hx + hw - 4.0, hy + 8.5, 4.0, 9.5), 2.0, 2.0)

        elif d_type == "speaker":
            # Speaker: width 17.0, height 20.0
            sx, sy = 3.5, 2.0
            sw, sh = 17.0, 20.0
            painter.drawRoundedRect(QRectF(sx, sy, sw, sh), 3.0, 3.0)
            painter.drawEllipse(QRectF(sx + sw * 0.35, sy + 3.0, sw * 0.3, sw * 0.3))
            painter.drawEllipse(QRectF(sx + sw * 0.2, sy + 10.0, sw * 0.6, sw * 0.6))

        elif d_type in ("gamepad", "gaming_input"):
            # Gamepad: width 21.0, height 15.0
            gx, gy = 1.5, 4.5
            gw, gh = 21.0, 15.0
            painter.drawRoundedRect(QRectF(gx, gy, gw, gh), 4.5, 4.5)
            # D-pad cross on left
            cx = gx + gw * 0.28
            cy = gy + gh * 0.5
            pen_thin = QPen(color, 1.4)
            painter.setPen(pen_thin)
            painter.drawLine(QPointF(cx - 3, cy), QPointF(cx + 3, cy))
            painter.drawLine(QPointF(cx, cy - 3), QPointF(cx, cy + 3))
            # Buttons on right
            bx = gx + gw * 0.72
            by = gy + gh * 0.5
            painter.drawPoint(QPointF(bx, by - 2))
            painter.drawPoint(QPointF(bx + 2, by))
            painter.drawPoint(QPointF(bx - 2, by))
            painter.drawPoint(QPointF(bx, by + 2))

        elif d_type == "pen":
            # Stylus: length 21.0
            path = QPainterPath()
            path.moveTo(3.0, 21.0)
            path.lineTo(19.0, 5.0)
            path.lineTo(21.0, 7.0)
            path.lineTo(5.0, 23.0)
            path.closeSubpath()
            painter.drawPath(path)
            painter.drawLine(QPointF(3.0, 21.0), QPointF(1.5, 22.5))

        elif d_type == "battery":
            # Battery: width 20.0, height 13.0
            bx, by = 1.5, 5.5
            bw, bh = 18.0, 13.0
            painter.drawRoundedRect(QRectF(bx, by, bw, bh), 2.5, 2.5)
            painter.fillRect(QRectF(bx + bw, by + bh * 0.25, 2.0, bh * 0.5), QBrush(color))
            # Battery fill blocks
            fill_blocks = max(1, min(4, int(round((pct / 100.0) * 4))))
            block_w = 3.0
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            for i in range(fill_blocks):
                painter.drawRoundedRect(QRectF(bx + 2.5 + i * 3.6, by + 2.5, block_w, bh - 5.0), 1.0, 1.0)

        elif d_type == "phone":
            # Phone: width 13.0, height 20.0
            px, py = 5.5, 2.0
            pw, ph = 13.0, 20.0
            painter.drawRoundedRect(QRectF(px, py, pw, ph), 3.0, 3.0)
            painter.drawPoint(QPointF(px + pw / 2, py + ph - 2.5))

        else:
            # Generic Bluetooth rune
            cx = size / 2
            cy = size / 2
            painter.drawEllipse(QRectF(cx - 6, cy - 6, 12, 12))
            painter.drawPoint(QPointF(cx, cy))

    @classmethod
    def _draw_charging_bolt(cls, painter: QPainter, size: int) -> None:
        """Draw prominent cyan charging bolt."""
        painter.setBrush(QBrush(cls.COLOR_CHARGING))
        painter.setPen(QPen(QColor("#11111b"), 1.2))
        bolt = QPainterPath()
        bolt.moveTo(size - 3, size - 11)
        bolt.lineTo(size - 7, size - 6)
        bolt.lineTo(size - 4, size - 6)
        bolt.lineTo(size - 6, size - 1)
        bolt.lineTo(size - 1, size - 7)
        bolt.lineTo(size - 4, size - 7)
        bolt.closeSubpath()
        painter.drawPath(bolt)

    @classmethod
    def _draw_percent_badge_pixmap(cls, device: BatteryDevice, scale: float = 2.0) -> QPixmap:
        """
        Badge style: Displays large bold percentage number filling the icon area.
        """
        size = 24
        w = int(size * scale)
        h = int(size * scale)

        pixmap = QPixmap(w, h)
        pixmap.fill(Qt.transparent)
        pixmap.setDevicePixelRatio(scale)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.TextAntialiasing)

        bat_color = cls.get_battery_color(device.percentage, device.is_charging)

        bg_rect = QRectF(1.0, 1.0, size - 2.0, size - 2.0)
        painter.setBrush(QBrush(QColor(24, 24, 37, 220)))
        painter.setPen(QPen(bat_color, 1.5))
        painter.drawRoundedRect(bg_rect, 6.0, 6.0)

        painter.setPen(bat_color)
        font_size = 8 if device.percentage == 100 else 9
        painter.setFont(QFont("Sans", font_size, QFont.Bold))
        text = f"{device.percentage}"
        painter.drawText(bg_rect, Qt.AlignCenter, text)

        if device.duplicate_index is not None:
            badge_d = 8.5
            bx = size - badge_d
            by = 0
            badge_rect = QRectF(bx, by, badge_d, badge_d)
            painter.setBrush(QBrush(cls.COLOR_BADGE_BG))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(badge_rect)
            painter.setPen(cls.COLOR_BADGE_FG)
            painter.setFont(QFont("Sans", 5, QFont.Bold))
            painter.drawText(badge_rect, Qt.AlignCenter, str(device.duplicate_index))

        painter.end()
        return pixmap

    @classmethod
    def _draw_stacked_pixmap(cls, device: BatteryDevice, scale: float = 2.0) -> QPixmap:
        """Stacked style fallback."""
        return cls._draw_system_sized_pixmap(device, scale=scale)

    @classmethod
    def create_device_icon_pixmap(
        cls,
        device_type: str,
        size: int = 42,
        duplicate_index: Optional[int] = None,
        fg_color: Optional[QColor] = None
    ) -> QPixmap:
        """Create a standalone device icon pixmap for UI cards, perfectly centered."""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        # Scale from 24x24 base vector coordinate space to target size for exact centering
        scale_factor = size / 24.0
        painter.scale(scale_factor, scale_factor)

        dummy_dev = BatteryDevice(
            id="dummy",
            name="dummy",
            device_type=device_type,
            percentage=100,
            duplicate_index=duplicate_index
        )
        color = fg_color or cls.COLOR_FG
        cls._draw_large_device_vector(painter, 24, dummy_dev, color)

        if duplicate_index is not None:
            badge_d = 9.5
            bx = 24.0 - badge_d + 0.5
            by = 0.5
            badge_rect = QRectF(bx, by, badge_d, badge_d)
            painter.setBrush(QBrush(cls.COLOR_BADGE_BG))
            painter.setPen(QPen(QColor("#11111b"), 1.2))
            painter.drawEllipse(badge_rect)
            painter.setPen(cls.COLOR_BADGE_FG)
            badge_font = QFont("Sans", 6, QFont.Bold)
            painter.setFont(badge_font)
            painter.drawText(badge_rect, Qt.AlignCenter, str(duplicate_index))

        painter.end()
        return pixmap

    @classmethod
    def create_app_logo(cls, size: int = 128) -> QPixmap:
        """
        Create a distinctive, professional cyber-energy app logo:
        - Deep gradient squircle background (violet to midnight)
        - Circular energy track with emerald/cyan glowing arc
        - Modern 3D glass battery with glowing emerald cells
        - Central lightning energy bolt
        """
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        # 1. Background squircle with rich modern gradient
        bg_path = QPainterPath()
        bg_rect = QRectF(2, 2, size - 4, size - 4)
        bg_path.addRoundedRect(bg_rect, size * 0.26, size * 0.26)

        grad = QLinearGradient(0, 0, size, size)
        grad.setColorAt(0.0, QColor("#4338ca"))  # Vivid indigo
        grad.setColorAt(0.5, QColor("#312e81"))  # Deep indigo
        grad.setColorAt(1.0, QColor("#0f172a"))  # Dark midnight
        painter.fillPath(bg_path, QBrush(grad))

        # Border stroke
        painter.setPen(QPen(QColor(255, 255, 255, 50), 1.5))
        painter.drawPath(bg_path)

        # 2. Glowing circular energy track in background
        cx, cy = size / 2, size / 2
        r_track = size * 0.36
        pen_track = QPen(QColor(99, 102, 241, 60), size * 0.05, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen_track)
        painter.drawEllipse(QPointF(cx, cy), r_track, r_track)

        # 3. Outer glowing battery gauge arc (Green to Cyan gradient)
        gauge_path = QPainterPath()
        gauge_rect = QRectF(cx - r_track, cy - r_track, r_track * 2, r_track * 2)
        gauge_path.arcMoveTo(gauge_rect, -45)
        gauge_path.arcTo(gauge_rect, -45, 270)
        pen_gauge = QPen(QColor("#10b981"), size * 0.055, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen_gauge)
        painter.drawPath(gauge_path)

        # 4. Center: Sleek vertical modern battery
        bw = size * 0.32
        bh = size * 0.44
        bx = cx - bw / 2
        by = cy - bh / 2 + size * 0.02

        # Positive terminal cap
        cap_w = bw * 0.40
        cap_h = size * 0.04
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#cbd5e1"))
        painter.drawRoundedRect(QRectF(cx - cap_w / 2, by - cap_h, cap_w, cap_h), 2, 2)

        # Battery glass body
        bat_body = QRectF(bx, by, bw, bh)
        painter.setBrush(QColor(15, 23, 42, 200))
        pen_bat = QPen(QColor("#f8fafc"), size * 0.035, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen_bat)
        painter.drawRoundedRect(bat_body, size * 0.06, size * 0.06)

        # Energy fill (glowing emerald)
        fill_margin = size * 0.04
        fill_h = bh * 0.65
        fill_rect = QRectF(bx + fill_margin, by + bh - fill_h - fill_margin / 2, bw - fill_margin * 2, fill_h)
        fill_grad = QLinearGradient(0, by + bh, 0, by)
        fill_grad.setColorAt(0.0, QColor("#059669"))
        fill_grad.setColorAt(1.0, QColor("#10b981"))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(fill_grad))
        painter.drawRoundedRect(fill_rect, size * 0.04, size * 0.04)

        # Lightning spark in center
        bolt = QPainterPath()
        bolt_cx = cx
        bolt_cy = cy + size * 0.02
        bs = size * 0.22
        bolt.moveTo(bolt_cx + bs * 0.1, bolt_cy - bs * 0.45)
        bolt.lineTo(bolt_cx - bs * 0.25, bolt_cy)
        bolt.lineTo(bolt_cx + bs * 0.05, bolt_cy)
        bolt.lineTo(bolt_cx - bs * 0.1, bolt_cy + bs * 0.45)
        bolt.lineTo(bolt_cx + bs * 0.3, bolt_cy - bs * 0.05)
        bolt.lineTo(bolt_cx, bolt_cy - bs * 0.05)
        bolt.closeSubpath()

        painter.setBrush(QColor("#ffffff"))
        painter.drawPath(bolt)

        painter.end()
        return pixmap
