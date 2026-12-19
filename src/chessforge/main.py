"""ChessForge entry point: python -m chessforge.main"""

import sys

from PySide6.QtWidgets import QApplication

from chessforge.app.main_window import MainWindow
from chessforge.infrastructure.database import OpeningRepository, default_db_path
from chessforge.infrastructure.tactics_db import TacticRepository
from chessforge.services.openings import OpeningService
from chessforge.services.repertoire_import import builtin_repertoire_path


def main() -> int:
    app = QApplication(sys.argv)
    service = OpeningService(OpeningRepository(default_db_path()))
    service.ensure_samples()
    repertoire = builtin_repertoire_path()
    if repertoire.exists():
        service.import_repertoire(repertoire)
    window = MainWindow(service, TacticRepository(default_db_path()))
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
