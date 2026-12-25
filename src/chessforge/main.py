"""ChessForge entry point: python -m chessforge.main"""

import sys

from PySide6.QtWidgets import QApplication

from chessforge.app.main_window import MainWindow
from chessforge.infrastructure.database import OpeningRepository, default_db_path
from chessforge.infrastructure.tactics_db import TacticRepository
from chessforge.services.openings import OpeningService


def main() -> int:
    app = QApplication(sys.argv)
    service = OpeningService(OpeningRepository(default_db_path()))
    service.install_default_content()
    window = MainWindow(service, TacticRepository(default_db_path()))
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
