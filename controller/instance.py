"""Uma janela por sessão. Sinalize a janela ativa sem abrir a serial."""
from pathlib import Path

from PySide6.QtCore import QFileSystemWatcher, QLockFile, QStandardPaths


class Instance:
    def __init__(self, directory=None):
        root = directory or QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.RuntimeLocation)
        if not root:
            raise RuntimeError("Diretório da sessão indisponível. Confira XDG_RUNTIME_DIR.")
        self.folder = Path(root) / "noru-lcd-studio"
        self.folder.mkdir(mode=0o700, exist_ok=True)
        self.request = self.folder / "show"
        self.lock = QLockFile(str(self.folder / "studio.lock"))
        self.lock.setStaleLockTime(0)
        self.watcher = QFileSystemWatcher()

    def acquire(self, automatic=False):
        if self.lock.tryLock(0):
            return True
        if self.lock.error() != QLockFile.LockError.LockFailedError:
            raise RuntimeError("Não foi possível reservar o diretório da sessão.")
        if not automatic:
            self.request.touch(mode=0o600)
        return False

    def attach(self, window):
        def show_existing():
            try:
                self.request.unlink()
            except FileNotFoundError:
                return
            if not window.closing:
                window.restore_window()

        self.watcher.directoryChanged.connect(show_existing)
        if not self.watcher.addPath(str(self.folder)):
            raise RuntimeError("Falha ao monitorar o diretório da sessão.")
        show_existing()

    def close(self):
        if self.lock.isLocked():
            self.watcher.removePath(str(self.folder))
            self.lock.unlock()
