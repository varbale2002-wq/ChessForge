"""ChessForge entry point: python -m chessforge.main"""

import sys

from PySide6.QtWidgets import QApplication

from chessforge.app.main_window import MainWindow
from chessforge.infrastructure.database import OpeningRepository, default_db_path
from chessforge.services.openings import OpeningService


def main() -> int:
    app = QApplication(sys.argv)
    service = OpeningService(OpeningRepository(default_db_path()))
    service.ensure_samples()
    window = MainWindow(service)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
