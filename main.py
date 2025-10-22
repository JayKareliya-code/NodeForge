# main.py
import sys
from PyQt6.QtWidgets import QApplication
from nodeforge.gui.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # Create the main window, which handles everything else
    window = MainWindow()
    window.show()

    sys.exit(app.exec())