import sys
from PyQt5.QtWidgets import QApplication, QMessageBox
from embedded_mysql import start_mysql, stop_mysql
from manager import ChickenShopManagement
from ui.main_window import MainWindow
from ui.splash import SplashScreen

import logging

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s:%(name)s:%(message)s"
)

logging.getLogger("mysql").setLevel(logging.WARNING)
logging.getLogger("mysql.connector").setLevel(logging.WARNING)



from ui.styles import apply_styles

def main():
    app = QApplication(sys.argv)
    apply_styles(app)

    # 1. Show splash immediately
    splash = SplashScreen()
    splash.show()
    app.processEvents()   # force paint

    try:
        # 2. Start embedded MySQL (blocking)
        splash.set_status("Starting database server…")
        app.processEvents()
        start_mysql()

        # 3. Connect to database
        splash.set_status("Connecting to database…")
        app.processEvents()
        manager = ChickenShopManagement()

        # 4. Create main window WITH manager
        splash.set_status("Loading application…")
        app.processEvents()
        window = MainWindow(manager)

    except Exception as e:
        QMessageBox.critical(
            None,
            "Startup Error",
            f"Failed to start application:\n\n{e}"
        )
        sys.exit(1)

    # 5. Close splash, show main UI
    splash.close()
    window.show()

    exit_code = app.exec_()
    stop_mysql()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
