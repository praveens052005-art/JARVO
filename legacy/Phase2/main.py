import sys
from PySide6.QtWidgets import QApplication
from interface import JarvoWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("JARVO")
    window = JarvoWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
