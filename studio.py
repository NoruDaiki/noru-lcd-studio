"""Interface gráfica opcional do Noru LCD Studio para Linux."""
from pathlib import Path
from threading import Event
from types import SimpleNamespace
import sys

from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QLabel, QPushButton,
    QSizePolicy, QSpinBox, QVBoxLayout, QWidget,
)

from controller.device import open_panel
from controller.media import frames
from controller.player import run


class Task(QThread):
    frame = Signal(bytes)
    panel = Signal(dict)
    error = Signal(str)

    def __init__(self, action, path, fps, size):
        super().__init__()
        self.args = SimpleNamespace(action=action, file=path, fps=fps)
        self.size = size
        self.stop = Event()

    def run(self):
        try:
            if self.args.action == "preview":
                stream = frames(self.args.file, *self.size, self.args.fps, stop=self.stop)
                try:
                    jpeg = next(stream, None)
                    if jpeg:
                        self.frame.emit(jpeg)
                finally:
                    stream.close()
                return
            with open_panel() as port:
                if not self.stop.wait(.25):
                    run(port, self.args, stop=self.stop, on_frame=self.frame.emit,
                        on_info=self.panel.emit)
        except Exception as exc:
            self.error.emit(str(exc))


STYLE = """
QWidget {background:#101017; color:#f2f1fc; font: 14px 'Sans Serif'}
QLabel#title {font-size:24px; font-weight:700}
QLabel#panel {color:#b6afcf}
QLabel#status {color:#bcabff}
QLabel#screen {background:#08080e; color:#a9a5bd; border:1px solid #38334a; border-radius:12px}
QPushButton,QSpinBox {background:#292738; border:1px solid #423f55; padding:10px 16px; border-radius:8px}
QPushButton:hover {background:#403c56}
QPushButton#play {background:#7241df; font-weight:700}
QPushButton#play:hover {background:#8555ed}
QPushButton:disabled,QPushButton#play:disabled,QSpinBox:disabled {background:#1d1c27; color:#807c94; border-color:#292737}
"""


class Studio(QWidget):
    def __init__(self):
        super().__init__()
        self.path = self.task = self.image = None
        self.resolution = (1024, 600)
        self.closing = False
        self.setWindowTitle("Noru LCD Studio · 0.3.0")
        self.resize(850, 690)
        self.setMinimumSize(650, 460)
        self.setStyleSheet(STYLE)
        box = QVBoxLayout(self)
        box.setContentsMargins(24, 22, 24, 20)
        box.setSpacing(14)
        top = QHBoxLayout()
        top.addWidget(QLabel("Noru LCD Studio", objectName="title"))
        top.addStretch()
        self.detect = QPushButton("Consultar tela")
        self.detect.clicked.connect(lambda: self.start("info"))
        top.addWidget(self.detect)
        box.addLayout(top)
        self.panel = QLabel("HONGTAI   /   USB 33c3:7792", objectName="panel")
        box.addWidget(self.panel)
        self.screen = QLabel("Selecione um arquivo para visualizar", objectName="screen")
        self.screen.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.screen.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        box.addWidget(self.screen, 1)
        row = QHBoxLayout()
        self.browse = QPushButton("Abrir mídia…")
        self.browse.clicked.connect(self.choose)
        row.addWidget(self.browse)
        self.name = QLabel("MP4, GIF, PNG ou JPEG")
        self.name.setTextFormat(Qt.TextFormat.PlainText)
        self.name.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        row.addWidget(self.name, 1)
        self.fps = QSpinBox()
        self.fps.setRange(1, 30)
        self.fps.setValue(15)
        self.fps.setSuffix(" FPS")
        row.addWidget(self.fps)
        self.play = QPushButton("Reproduzir", objectName="play")
        self.play.clicked.connect(lambda: self.start("play"))
        self.halt = QPushButton("Parar")
        self.halt.clicked.connect(self.cancel)
        row.addWidget(self.play)
        row.addWidget(self.halt)
        box.addLayout(row)
        self.status = QLabel("Pronto", objectName="status")
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        box.addWidget(self.status)
        self.controls()

    def controls(self):
        idle = self.task is None
        for widget in (self.detect, self.browse, self.fps):
            widget.setEnabled(idle)
        self.play.setEnabled(idle and self.path is not None)
        self.halt.setEnabled(not idle)

    def choose(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Escolher mídia", str(self.path.parent if self.path else Path.home()),
            "Mídia (*.mp4 *.gif *.png *.jpg *.jpeg *.webm *.mkv);;Todos (*)")
        if path:
            self.load(Path(path))

    def load(self, path):
        self.path = path
        self.name.setText(path.name)
        self.name.setToolTip(str(path))
        self.fps.setValue(1 if path.suffix.lower() in (".png", ".jpg", ".jpeg") else 15)
        self.image = None
        self.screen.clear()
        self.start("preview")

    def start(self, action):
        if self.task:
            return
        self.failed = False
        self.task = Task(action, self.path, self.fps.value(), self.resolution)
        self.task.frame.connect(self.display)
        self.task.panel.connect(self.identify)
        self.task.error.connect(self.failure)
        self.task.finished.connect(self.done)
        self.status.setText("Preparando prévia…" if action == "preview" else "Acessando a tela…")
        self.controls()
        self.task.start()

    def identify(self, data):
        w, h = data.get("width"), data.get("height")
        if all(type(n) is int and 0 < n <= 4096 for n in (w, h)):
            self.resolution = w, h
        self.panel.setTextFormat(Qt.TextFormat.PlainText)
        self.panel.setText(f"{data.get('model', '?')}   /   {w} × {h}   /   Firmware {data.get('version', '?')}")

    def display(self, jpeg):
        self.image = QPixmap()
        self.image.loadFromData(jpeg, "JPEG")
        self.fit()
        if self.task and self.task.args.action == "play" and not self.task.stop.is_set():
            self.status.setText("Transmitindo em loop")

    def fit(self):
        if self.image:
            self.screen.setPixmap(self.image.scaled(
                self.screen.contentsRect().size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()

    def failure(self, message):
        self.failed = True
        self.status.setText(message)

    def cancel(self):
        if self.task:
            self.task.stop.set()
            self.halt.setEnabled(False)
            self.status.setText("Encerrando…")

    def done(self):
        if not self.failed:
            self.status.setText("Interrompido" if self.task.stop.is_set() else
                                "Prévia local" if self.task.args.action == "preview" else "Pronto")
        self.task.deleteLater()
        self.task = None
        self.controls()
        if self.closing:
            QTimer.singleShot(0, self.close)

    def closeEvent(self, event):
        if self.task:
            self.closing = True
            self.cancel()
            event.ignore()
        else:
            event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Studio()
    window.show()
    sys.exit(app.exec())
