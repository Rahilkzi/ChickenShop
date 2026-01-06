import sys
from embedded_mysql import start_mysql, stop_mysql
from ui.main_window import MainWindow
import time
from PyQt5.QtWidgets import (QApplication)


def main():
    # 1) Start bundled server
    start_mysql()
    time.sleep(5)


    # 2) Start your Qt app
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    exit_code = app.exec_()

    # 3) On exit, stop mysql
    stop_mysql()
    sys.exit(exit_code)

if __name__ == '__main__':
    main()