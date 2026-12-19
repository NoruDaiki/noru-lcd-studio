"""Interface gráfica opcional do Noru LCD Studio para Linux."""
from pathlib import Path
from threading import Event
from types import SimpleNamespace
import sys

from PySide6.QtCore import Qt, QThread, Signal, QTimer, QSettings, QEvent
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QComboBox, QMenu, QStyle, QSystemTrayIcon, QSizePolicy, QSpinBox, QVBoxLayout, QWidget,
)

from controller.device import open_panel
from controller import startup
from controller.media import frames, static_file
from controller.player import run


class Task(QThread):
    frame = Signal(bytes)
    panel = Signal(dict)
    error = Signal(str)

    def __init__(self, action, path, fps, size, rotation):
        super().__init__()
        self.args = SimpleNamespace(action=action, file=path, fps=fps, rotation=rotation)
        self.size = size
        self.stop = Event()
        self.paused = Event()

    def run(self):
        try:
            if self.args.action == "preview":
                stream = frames(self.args.file, *self.size, self.args.fps,
                                stop=self.stop, rotation=self.args.rotation)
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
                        on_info=self.panel.emit, paused=self.paused)
        except Exception as exc:
            self.error.emit(str(exc))


STYLE = """
QWidget {background:#101017; color:#f2f1fc; font: 14px 'Sans Serif'}
QLabel#title {font-size:24px; font-weight:700}
QLabel#panel {color:#b6afcf}
QLabel#status {color:#bcabff}
QLabel#screen {background:#08080e; color:#a9a5bd; border:1px solid #38334a; border-radius:12px}
QPushButton,QSpinBox,QComboBox {background:#292738; border:1px solid #423f55; padding:10px 16px; border-radius:8px}
QPushButton:hover {background:#403c56}
QPushButton#play {background:#7241df; font-weight:700}
QPushButton#play:hover {background:#8555ed}
QPushButton:disabled,QPushButton#play:disabled,QSpinBox:disabled {background:#1d1c27; color:#807c94; border-color:#292737}
"""


class Studio(QWidget):
    def __init__(self, *, autostart=False, settings=None):
        super().__init__()
        self.path = self.task = self.image = None
        self.settings = settings if settings is not None else QSettings("Noru", "LCDStudio")
        self.tray = None
        self.resolution = (1024, 600)
        self.closing = False
        self.setWindowTitle("Noru LCD Studio · 0.4.1")
        self.resize(930, 710)
        self.setMinimumSize(740, 470)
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
        self.pause = QPushButton("Pausar")
        self.pause.clicked.connect(self.toggle_pause)
        row.addWidget(self.pause)
        row.addWidget(self.halt)
        box.addLayout(row)
        self.status = QLabel("Pronto", objectName="status")
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        box.addWidget(self.status)
        options = QHBoxLayout()
        self.auto = QCheckBox("Reproduzir ao entrar no sistema")
        self.auto.setChecked(startup.entry().is_file())
        self.auto.toggled.connect(self.change_startup)
        self.rotation = QComboBox()
        self.rotation.setAccessibleName("Rotação da mídia")
        self.rotation.setToolTip("Pare a reprodução para ajustar a orientação da mídia.")
        for angle, label in ((0, "0° · Original"), (90, "90° · Direita"),
                             (180, "180° · Inverter"), (270, "270° · Esquerda")):
            self.rotation.addItem(label, angle)
        saved = self.settings.value("rotation", 0, type=int)
        self.rotation.setCurrentIndex(max(0, self.rotation.findData(saved)))
        self.rotation.currentIndexChanged.connect(self.rotate_media)
        options.addWidget(QLabel("Rotação"))
        options.addWidget(self.rotation)
        options.addSpacing(12)
        options.addWidget(self.auto)
        options.addStretch()
        self.hide_button = QPushButton("Ocultar na bandeja")
        self.hide_button.clicked.connect(self.hide_to_tray)
        options.addWidget(self.hide_button)
        box.addLayout(options)
        self.setup_tray()
        self.controls()
        self.fps.valueChanged.connect(self.save)
        last = self.settings.value("media", "", type=str)
        if last and Path(last).is_file():
            self.load(Path(last), restore=True, autoplay=autostart)
        elif last:
            self.status.setText("Última mídia indisponível. Abra outro arquivo.")
        elif autostart:
            self.status.setText("Escolha a mídia para os próximos logins.")

    def rotate_media(self):
        self.settings.setValue("rotation", self.rotation.currentData())
        self.settings.sync()
        if self.path and not self.task:
            self.image = None
            self.screen.clear()
            self.start("preview")

    def save(self):
        if self.path:
            self.settings.setValue("media", str(self.path.absolute()))
            self.settings.setValue("fps", self.fps.value())
            self.settings.sync()

    def change_startup(self, checked):
        try:
            startup.configure(checked)
            self.save()
            self.status.setText("Reprodução ativada para o próximo login." if checked
                                else "Inicialização automática desativada.")
        except (OSError, ValueError) as exc:
            self.auto.blockSignals(True)
            self.auto.setChecked(startup.entry().is_file())
            self.auto.blockSignals(False)
            self.status.setText(str(exc))

    def setup_tray(self):
        icon = self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay)
        self.setWindowIcon(icon)
        if not QSystemTrayIcon.isSystemTrayAvailable():
            self.hide_button.hide()
            return
        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("Noru LCD Studio")
        menu = QMenu(self)
        menu.addAction("Mostrar janela", self.restore_window)
        self.tray_pause = menu.addAction("Pausar", self.toggle_pause)
        self.tray_stop = menu.addAction("Parar", self.cancel)
        menu.addSeparator()
        menu.addAction("Sair", self.exit_from_tray)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.tray_click)
        self.tray.show()

    def exit_from_tray(self):
        self.closing = True
        if self.task:
            self.cancel()
        else:
            self.tray.hide()
            QApplication.quit()

    def tray_click(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger,
                      QSystemTrayIcon.ActivationReason.DoubleClick):
            self.restore_window()

    def restore_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def hide_to_tray(self):
        if self.tray and QSystemTrayIcon.isSystemTrayAvailable():
            self.hide()

    def changeEvent(self, event):
        super().changeEvent(event)
        if (event.type() == QEvent.Type.WindowStateChange and self.isMinimized()
                and getattr(self, "tray", None)):
            QTimer.singleShot(0, self.hide_to_tray)

    def toggle_pause(self):
        if not self.task or not self.pause.isEnabled():
            return
        if self.task.paused.is_set():
            self.task.paused.clear()
            self.status.setText("Transmitindo em loop")
        else:
            self.task.paused.set()
            self.status.setText("Pausado · mantendo o quadro a 1 FPS")
        self.pause.setText("Retomar" if self.task.paused.is_set() else "Pausar")
        if self.tray:
            self.tray_pause.setText(self.pause.text())

    def controls(self):
        idle = self.task is None
        for widget in (self.detect, self.browse, self.fps, self.rotation):
            widget.setEnabled(idle)
        self.play.setEnabled(idle and self.path is not None)
        self.halt.setEnabled(not idle)
        self.pause.setEnabled(False)
        self.pause.setText("Pausar")
        if self.tray:
            self.tray_pause.setText("Pausar")
            self.tray_pause.setEnabled(False)
            self.tray_stop.setEnabled(not idle)

    def choose(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Escolher mídia", str(self.path.parent if self.path else Path.home()),
            "Mídia (*.mp4 *.gif *.png *.jpg *.jpeg *.webm *.mkv);;Todos (*)")
        if path:
            self.load(Path(path))

    def load(self, path, *, restore=False, autoplay=False):
        self.path = path
        self.name.setText(path.name)
        self.name.setToolTip(str(path))
        rate = 1 if static_file(path) else 15
        if restore:
            rate = self.settings.value("fps", rate, type=int)
        self.fps.setValue(rate)
        self.save()
        self.image = None
        self.screen.clear()
        self.start("play" if autoplay else "preview")

    def start(self, action):
        if self.task:
            return
        self.failed = False
        self.task = Task(action, self.path, self.fps.value(), self.resolution,
                         self.rotation.currentData())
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
            self.pause.setEnabled(True)
            if self.tray:
                self.tray_pause.setEnabled(True)
            if not self.task.paused.is_set():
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
        if not self.isVisible() and not self.closing:
            self.restore_window()
        self.status.setText(message)

    def cancel(self):
        if self.task:
            self.task.stop.set()
            self.halt.setEnabled(False)
            self.pause.setEnabled(False)
            if self.tray:
                self.tray_pause.setEnabled(False)
                self.tray_stop.setEnabled(False)
            self.status.setText("Encerrando…")

    def done(self):
        if not self.failed:
            self.status.setText("Interrompido" if self.task.stop.is_set() else
                                "Prévia local" if self.task.args.action == "preview" else "Pronto")
        self.task.deleteLater()
        self.task = None
        self.controls()
        if self.closing:
            if self.tray and not self.isVisible():
                self.exit_from_tray()
            else:
                QTimer.singleShot(0, self.close)

    def closeEvent(self, event):
        if self.task:
            self.closing = True
            self.cancel()
            event.ignore()
        else:
            if self.tray:
                self.tray.hide()
            event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    automatic = "--autostart" in sys.argv
    window = Studio(autostart=automatic)
    if not (automatic and window.task and window.tray):
        window.show()
    sys.exit(app.exec())
