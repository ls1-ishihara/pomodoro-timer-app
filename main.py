from __future__ import annotations

import sys
import threading
import time

from PySide6.QtCore import QByteArray, QEvent, QPoint, QPointF, QRectF, QSettings, Qt, QTimer
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QKeyEvent,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPen,
)
from PySide6.QtWidgets import QApplication, QMessageBox, QWidget

from pomodoro import Phase, PomodoroTimer, make_beep_wav

WORK_COLOR = QColor(245, 246, 250)
BREAK_COLOR = QColor(74, 222, 128)
OUTLINE_COLOR = QColor(0, 0, 0, 160)
FRAME_COLOR = QColor(59, 130, 246, 220)
REFERENCE_TEXT = "25:00"


def play_sound(data: bytes) -> None:
    try:
        import winsound
    except ImportError:
        QApplication.beep()
        return
    threading.Thread(
        target=winsound.PlaySound, args=(data, winsound.SND_MEMORY), daemon=True
    ).start()


class PomodoroWindow(QWidget):
    EDGE = 8

    def __init__(self) -> None:
        super().__init__()
        self.timer = PomodoroTimer()
        self._beep = make_beep_wav()
        self._start_beep = make_beep_wav(beeps=1)
        self.setWindowTitle("ポモドーロタイマー")
        self.setMinimumSize(120, 50)
        self.resize(320, 130)
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._ticker = QTimer(self)
        self._ticker.setInterval(200)
        self._ticker.timeout.connect(self._tick)
        self._ticker.start()

        self._settings = QSettings("PomodoroTimer", "PomodoroTimer")
        geometry = self._settings.value("window/geometry")
        if self._settings.status() != QSettings.Status.NoError:
            QMessageBox.warning(self, "設定の読み込みエラー", "前回の位置とサイズを読み込めませんでした。")
        elif geometry is not None:
            if not isinstance(geometry, QByteArray) or not self.restoreGeometry(geometry):
                QMessageBox.warning(self, "設定の読み込みエラー", "保存された位置とサイズが不正です。")

    def _tick(self) -> None:
        if self.timer.tick(time.monotonic()):
            play_sound(self._beep)
        self.update()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        key = event.key()
        if key == Qt.Key.Key_Escape:
            self.close()
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.timer.press_enter(time.monotonic()):
                play_sound(self._start_beep)
            self.update()
        else:
            super().keyPressEvent(event)

    def _edges(self, pos: QPoint) -> Qt.Edge:
        edges = Qt.Edge(0)
        if pos.x() <= self.EDGE:
            edges |= Qt.Edge.LeftEdge
        elif pos.x() >= self.width() - self.EDGE:
            edges |= Qt.Edge.RightEdge
        if pos.y() <= self.EDGE:
            edges |= Qt.Edge.TopEdge
        elif pos.y() >= self.height() - self.EDGE:
            edges |= Qt.Edge.BottomEdge
        return edges

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        edges = self._edges(event.position().toPoint())
        horizontal = Qt.Edge.LeftEdge | Qt.Edge.RightEdge
        vertical = Qt.Edge.TopEdge | Qt.Edge.BottomEdge
        if edges in (Qt.Edge.LeftEdge | Qt.Edge.TopEdge, Qt.Edge.RightEdge | Qt.Edge.BottomEdge):
            cursor = Qt.CursorShape.SizeFDiagCursor
        elif edges in (Qt.Edge.RightEdge | Qt.Edge.TopEdge, Qt.Edge.LeftEdge | Qt.Edge.BottomEdge):
            cursor = Qt.CursorShape.SizeBDiagCursor
        elif edges & horizontal:
            cursor = Qt.CursorShape.SizeHorCursor
        elif edges & vertical:
            cursor = Qt.CursorShape.SizeVerCursor
        else:
            cursor = Qt.CursorShape.SizeAllCursor
        self.setCursor(cursor)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        handle = self.windowHandle()
        if handle is None:
            return
        edges = self._edges(event.position().toPoint())
        if edges:
            handle.startSystemResize(edges)
        else:
            handle.startSystemMove()

    def _fitted_font(self) -> QFont:
        font = QFont("Segoe UI", weight=QFont.Weight.Bold)
        font.setPixelSize(100)
        metrics = QFontMetricsF(font)
        width = metrics.horizontalAdvance(REFERENCE_TEXT)
        height = metrics.capHeight()
        scale = min(self.width() * 0.9 / width, self.height() * 0.7 / height)
        font.setPixelSize(max(8, int(100 * scale)))
        return font

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.fillRect(self.rect(), Qt.GlobalColor.transparent)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        font = self._fitted_font()
        metrics = QFontMetricsF(font)
        text = self.timer.text
        x = (self.width() - metrics.horizontalAdvance(text)) / 2
        y = (self.height() + metrics.capHeight()) / 2
        path = QPainterPath()
        path.addText(QPointF(x, y), font, text)

        # アルファ 0 の画素はクリックが下の画面へ抜けるため、ほぼ透明な塗りで受け付ける範囲を決める。
        # 普段は文字を囲む四角形だけ、カーソルが乗っている間は端でリサイズできるよう全体にする。
        if self.underMouse():
            hit_area = QRectF(self.rect())
        else:
            pad = font.pixelSize() / 10
            hit_area = path.boundingRect().adjusted(-pad, -pad, pad, pad)
        painter.fillRect(hit_area, QColor(255, 255, 255, 3))

        color = BREAK_COLOR if self.timer.phase in (Phase.BREAK, Phase.DONE) else WORK_COLOR
        outline = QPen(OUTLINE_COLOR)
        outline.setWidthF(max(1.5, font.pixelSize() / 30))
        outline.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, outline)
        painter.fillPath(path, color)

        if self.isActiveWindow() and self.underMouse():
            # リサイズ位置の目安になる細い外枠（アクティブかつカーソルが乗っている時のみ）
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            painter.setPen(QPen(FRAME_COLOR, 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.ActivationChange:
            self.update()
        super().changeEvent(event)

    def enterEvent(self, event) -> None:
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event: QEvent) -> None:
        self.update()
        super().leaveEvent(event)

    def closeEvent(self, event) -> None:
        self._settings.setValue("window/geometry", self.saveGeometry())
        self._settings.sync()
        if self._settings.status() != QSettings.Status.NoError:
            QMessageBox.warning(self, "設定の保存エラー", "ウィンドウの位置とサイズを保存できませんでした。")
        event.accept()


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("ポモドーロタイマー")
    window = PomodoroWindow()
    window.show()
    window.activateWindow()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
