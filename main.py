from importlib.metadata import files
import sys

from PyQt5.QtWidgets import QApplication

from main_files.database import Database
from main_files.icons import load_icon
from main_files.main_window import MainWindow
from main_files.styles import DARK_STYLESHEET


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("MATCHPOINT")
    app.setOrganizationName("MATCHPOINT")
    app.setWindowIcon(load_icon("logo.ico"))
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLESHEET)

    database = Database()
    window = MainWindow(database)
    window.show()
    result = app.exec_()
    database.close()
    return result


if __name__ == "__main__":
    sys.exit(main())
