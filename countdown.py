import sys
import winsound
from PyQt5.QtWidgets import (
    QApplication, QWidget, QMenu, QAction, QInputDialog,
    QSlider, QLabel, QHBoxLayout
)
from PyQt5.QtCore import Qt, QTimer, QPoint, QRectF, pyqtSignal
from PyQt5.QtGui import (
    QPainter, QPainterPath, QColor, QLinearGradient,
    QFont, QPen, QBrush, QCursor
)


class CountdownTimer(QWidget):
    """Capsule-shaped countdown timer with frosted glass effect."""

    WIDTH = 320
    HEIGHT = 100
    RADIUS = HEIGHT // 2

    # Frosted glass palette
    BG_COLOR = QColor(255, 255, 255, 45)
    BORDER_COLOR = QColor(255, 255, 255, 90)
    BORDER_HOVER = QColor(255, 255, 255, 140)
    TEXT_COLOR = QColor(255, 255, 255, 230)
    TEXT_SHADOW = QColor(0, 0, 0, 80)
    PROGRESS_COLOR = QColor(100, 220, 255, 160)
    PROGRESS_BG = QColor(255, 255, 255, 25)
    BTN_COLOR = QColor(255, 255, 255, 60)
    BTN_HOVER = QColor(255, 255, 255, 100)
    FLASH_COLOR = QColor(255, 100, 100, 200)

    def __init__(self):
        super().__init__()
        self.total_seconds = 5 * 60
        self.remaining_seconds = self.total_seconds
        self.is_running = False
        self.is_finished = False
        self.flash_state = False
        self.drag_pos = QPoint()
        self.opacity_val = 0.85
        self.hover_btn = None

        self._init_ui()
        self._init_timer()

    # ---- Setup ----

    def _init_ui(self):
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowOpacity(self.opacity_val)
        self.setFixedSize(self.WIDTH, self.HEIGHT)
        self.setCursor(QCursor(Qt.OpenHandCursor))

        screen = QApplication.primaryScreen().geometry()
        self.move(
            (screen.width() - self.WIDTH) // 2,
            (screen.height() - self.HEIGHT) // 2
        )

    def _init_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_tick)
        self.flash_timer = QTimer(self)
        self.flash_timer.timeout.connect(self._on_flash)

    # ---- Shape ----

    def _capsule_path(self):
        """Left straight edge, right elliptical arc."""
        path = QPainterPath()
        w, h, r = self.WIDTH, self.HEIGHT, self.RADIUS
        path.moveTo(0, 0)
        path.lineTo(w - r, 0)
        path.arcTo(QRectF(w - h, 0, h, h), 90, -180)
        path.lineTo(0, h)
        path.closeSubpath()
        return path

    # ---- Painting ----

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        path = self._capsule_path()

        # Background
        bg = self.FLASH_COLOR if (self.is_finished and self.flash_state) else self.BG_COLOR
        painter.setClipPath(path)
        painter.fillRect(self.rect(), bg)

        # Glass highlight layers
        highlight = QLinearGradient(0, 0, 0, self.HEIGHT)
        highlight.setColorAt(0.0, QColor(255, 255, 255, 50))
        highlight.setColorAt(0.4, QColor(255, 255, 255, 10))
        highlight.setColorAt(1.0, QColor(0, 0, 0, 20))
        painter.fillRect(self.rect(), highlight)

        glow = QLinearGradient(0, 0, 0, self.HEIGHT)
        glow.setColorAt(0.0, QColor(255, 255, 255, 30))
        glow.setColorAt(0.5, QColor(255, 255, 255, 0))
        glow.setColorAt(1.0, QColor(255, 255, 255, 15))
        painter.setPen(Qt.NoPen)
        painter.setBrush(glow)
        painter.drawPath(path)
        painter.setClipping(False)

        # Border
        border = self.BORDER_HOVER if self.underMouse() else self.BORDER_COLOR
        painter.setPen(QPen(border, 1.5))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)

        self._draw_progress(painter)
        self._draw_time(painter)
        self._draw_buttons(painter)

    def _draw_progress(self, painter):
        if self.total_seconds == 0:
            return
        progress = self.remaining_seconds / self.total_seconds
        if progress <= 0:
            return

        arc_rect = QRectF(self.WIDTH - self.HEIGHT + 2, 2, self.HEIGHT - 4, self.HEIGHT - 4)
        painter.setPen(QPen(self.PROGRESS_BG, 3, Qt.SolidLine, Qt.RoundCap))
        painter.setBrush(Qt.NoBrush)
        painter.drawArc(arc_rect, 90 * 16, -180 * 16)

        span = int(-180 * 16 * progress)
        painter.setPen(QPen(self.PROGRESS_COLOR, 3.5, Qt.SolidLine, Qt.RoundCap))
        painter.drawArc(arc_rect, 90 * 16, span)

    def _draw_time(self, painter):
        mins = self.remaining_seconds // 60
        secs = self.remaining_seconds % 60
        time_str = f"{mins:02d}:{secs:02d}"

        font = QFont("Segoe UI", 28, QFont.DemiBold)
        font.setStyleHint(QFont.SansSerif)
        painter.setFont(font)

        text_rect = QRectF(20, 0, self.WIDTH - self.HEIGHT - 20, self.HEIGHT)

        # Shadow
        painter.setPen(QPen(self.TEXT_SHADOW, 0))
        painter.drawText(text_rect.adjusted(1, 1, 1, 1), Qt.AlignCenter, time_str)

        # Text
        painter.setPen(QPen(self.TEXT_COLOR, 0))
        painter.drawText(text_rect, Qt.AlignCenter, time_str)

    def _draw_buttons(self, painter):
        btn_y = self.HEIGHT // 2 - 12
        self._draw_btn(painter, self.WIDTH - 70, btn_y, 24, "play")
        self._draw_btn(painter, self.WIDTH - 38, btn_y, 24, "reset")

    def _draw_btn(self, painter, x, y, size, name):
        cx, cy = x + size // 2, y + size // 2
        r = size // 2

        color = self.BTN_HOVER if self.hover_btn == name else self.BTN_COLOR
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPoint(cx, cy), r, r)

        icon_color = QColor(255, 255, 255, 200)

        if name == "play":
            painter.setBrush(QBrush(icon_color))
            painter.setPen(Qt.NoPen)
            if self.is_running:
                bw, bh = 3, 10
                painter.drawRoundedRect(QRectF(cx - 5, cy - bh / 2, bw, bh), 1, 1)
                painter.drawRoundedRect(QRectF(cx + 2, cy - bh / 2, bw, bh), 1, 1)
            else:
                path = QPainterPath()
                path.moveTo(cx - 4, cy - 6)
                path.lineTo(cx - 4, cy + 6)
                path.lineTo(cx + 6, cy)
                path.closeSubpath()
                painter.drawPath(path)
        elif name == "reset":
            pen = QPen(icon_color, 1.8, Qt.SolidLine, Qt.RoundCap)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawArc(QRectF(cx - 6, cy - 6, 12, 12), 30 * 16, 300 * 16)
            painter.setBrush(QBrush(icon_color))
            painter.setPen(Qt.NoPen)
            arrow = QPainterPath()
            arrow.moveTo(cx + 5, cy - 7)
            arrow.lineTo(cx + 1, cy - 3)
            arrow.lineTo(cx + 6, cy - 2)
            arrow.closeSubpath()
            painter.drawPath(arrow)

    # ---- Mouse events ----

    def _btn_rects(self):
        btn_y = self.HEIGHT // 2 - 12
        return {
            "play": QRectF(self.WIDTH - 70, btn_y, 24, 24),
            "reset": QRectF(self.WIDTH - 38, btn_y, 24, 24),
        }

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        rects = self._btn_rects()
        if rects["play"].contains(event.pos()):
            self._toggle_timer()
        elif rects["reset"].contains(event.pos()):
            self._reset_timer()
        else:
            self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            self.setCursor(QCursor(Qt.ClosedHandCursor))

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and not self.drag_pos.isNull():
            self.move(event.globalPos() - self.drag_pos)
        else:
            old = self.hover_btn
            rects = self._btn_rects()
            if rects["play"].contains(event.pos()):
                self.hover_btn = "play"
            elif rects["reset"].contains(event.pos()):
                self.hover_btn = "reset"
            else:
                self.hover_btn = None
            if old != self.hover_btn:
                self.update()

    def mouseReleaseEvent(self, event):
        self.setCursor(QCursor(Qt.OpenHandCursor))

    def mouseDoubleClickEvent(self, event):
        self._set_time()

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: rgba(40, 40, 60, 220);
                border: 1px solid rgba(255, 255, 255, 60);
                border-radius: 8px;
                padding: 5px;
                color: white;
            }
            QMenu::item { padding: 6px 20px; border-radius: 4px; }
            QMenu::item:selected { background: rgba(100, 220, 255, 80); }
        """)

        if self.is_running:
            menu.addAction("⏸  暂停 (Space)").triggered.connect(self._toggle_timer)
        else:
            menu.addAction("▶  开始 (Space)").triggered.connect(self._toggle_timer)

        menu.addAction("↺  重置 (R)").triggered.connect(self._reset_timer)
        menu.addAction("⏱  设置时间...").triggered.connect(self._set_time)
        menu.addSeparator()

        opacity_menu = menu.addMenu("🎨  透明度")
        for val in [100, 85, 70, 50, 30]:
            action = QAction(f"  {val}%", self)
            action.triggered.connect(lambda checked, v=val: self._set_opacity(v / 100.0))
            opacity_menu.addAction(action)

        menu.addSeparator()
        menu.addAction("✕  退出").triggered.connect(QApplication.quit)
        menu.exec_(event.globalPos())

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space:
            self._toggle_timer()
        elif event.key() == Qt.Key_R:
            self._reset_timer()
        elif event.key() == Qt.Key_Escape:
            QApplication.quit()
        else:
            super().keyPressEvent(event)

    def enterEvent(self, event):
        self.hover_btn = None
        self.update()

    def leaveEvent(self, event):
        self.hover_btn = None
        self.update()

    # ---- Timer logic ----

    def _toggle_timer(self):
        if self.is_finished:
            self._reset_timer()
            return
        self.is_running = not self.is_running
        if self.is_running:
            self.timer.start(1000)
            self.flash_timer.stop()
        else:
            self.timer.stop()
        self.update()

    def _reset_timer(self):
        self.timer.stop()
        self.flash_timer.stop()
        self.is_running = False
        self.is_finished = False
        self.flash_state = False
        self.remaining_seconds = self.total_seconds
        self.update()

    def _set_time(self):
        self.timer.stop()
        self.is_running = False
        minutes, ok = QInputDialog.getInt(
            self, "设置倒计时", "分钟数:",
            self.total_seconds // 60, 0, 180, 1
        )
        if ok:
            self.total_seconds = minutes * 60
            self.remaining_seconds = self.total_seconds
            self.is_finished = False
            self.flash_state = False
        self.update()

    def _set_opacity(self, val):
        self.opacity_val = val
        self.setWindowOpacity(val)

    def _on_tick(self):
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.update()
        if self.remaining_seconds <= 0:
            self.timer.stop()
            self.is_running = False
            self.is_finished = True
            self.flash_timer.start(500)
            self._play_alarm()

    def _on_flash(self):
        self.flash_state = not self.flash_state
        self.update()

    def _play_alarm(self):
        try:
            for freq, dur in [(800, 200), (1000, 200), (1200, 300)]:
                winsound.Beep(freq, dur)
        except Exception:
            pass


class OpacitySlider(QWidget):
    """Floating opacity slider below the timer."""

    def __init__(self, timer_widget):
        super().__init__()
        self.timer_widget = timer_widget
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(160, 40)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)

        label = QLabel("◐")
        label.setStyleSheet("color: rgba(255,255,255,180); font-size: 14px;")
        layout.addWidget(label)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(10, 100)
        self.slider.setValue(int(timer_widget.opacity_val * 100))
        self.slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 4px;
                background: rgba(255,255,255,40);
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 14px; height: 14px;
                margin: -5px 0;
                background: rgba(255,255,255,200);
                border-radius: 7px;
            }
            QSlider::sub-page:horizontal {
                background: rgba(100,220,255,150);
                border-radius: 2px;
            }
        """)
        self.slider.valueChanged.connect(
            lambda v: self.timer_widget._set_opacity(v / 100.0)
        )
        layout.addWidget(self.slider)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    timer = CountdownTimer()
    timer.show()

    slider = OpacitySlider(timer)
    slider.move(timer.x(), timer.y() + timer.HEIGHT + 8)
    slider.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
