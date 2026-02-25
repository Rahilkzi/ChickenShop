import sys
import os
import subprocess
from manager import ChickenShopManagement
from config import Config
from embedded_mysql import get_mysql_paths
from PyQt5.QtWidgets import (QMainWindow, QTabWidget, QMessageBox, QFileDialog)
from PyQt5.QtGui import QFont

from ui.dashboard_tab import DashboardTab
from ui.sales_tab import SalesTab
from ui.customers_tab import CustomersTab
from ui.employes_tab import EmployeesTab
from ui.feed_tab import FeedTab
from ui.mortality_tab import MortalityTab
from ui.products_tab import ProductsTab
from ui.reports_tab import ReportsTab
from ui.expenses_tab import ExpensesTab
from ui.settings_dialog import SettingsDialog




class MainWindow(QMainWindow):
    def __init__(self,manager):
        super().__init__()
        try:
            self.manager = manager
            self.initUI()
        except Exception as e:
            QMessageBox.critical(None, "Database Error", 
                               f"Failed to connect to MySQL database:\n{str(e)}\n\n"
                               "Please ensure MySQL is running and check your database configuration.")
            sys.exit(1)
        
    def initUI(self):
        self.setWindowTitle("Chicken Shop Management System")
        # self.setGeometry(100, 100, 1200, 800)
        self.resize(1200, 800)
        self.setMinimumSize(1000, 600)


        
        # Create tabs
        self.tabs = QTabWidget()
        
        self.dashboard_tab = DashboardTab(self.manager)
        self.sales_tab = SalesTab(self.manager)
        self.customers_tab = CustomersTab(self.manager)
        self.employees_tab = EmployeesTab(self.manager)
        self.products_tab = ProductsTab(self.manager)
        self.feed_tab = FeedTab(self.manager)
        self.mortality_tab = MortalityTab(self.manager)
        self.expenses_tab = ExpensesTab(self.manager)
        self.reports_tab = ReportsTab(self.manager)
        
        self.tabs.addTab(self.dashboard_tab, "Dashboard")
        self.tabs.addTab(self.sales_tab, "Sales")
        self.tabs.addTab(self.customers_tab, "Customers")
        self.tabs.addTab(self.employees_tab, "Employees")
        self.tabs.addTab(self.products_tab, "Products")
        self.tabs.addTab(self.feed_tab, "Feed")
        self.tabs.addTab(self.mortality_tab, "Mortality")
        self.tabs.addTab(self.expenses_tab, "Expenses")
        self.tabs.addTab(self.reports_tab, "Reports")
        
        self.setCentralWidget(self.tabs)
        
        # Create menu bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu('File')
        
        
        backup_action = file_menu.addAction("Backup Database")
        backup_action.triggered.connect(self.backup_database)

        restore_action = file_menu.addAction("Restore Database")
        restore_action.triggered.connect(self.restore_database)

        file_menu.addSeparator()

        settings_action = file_menu.addAction("Settings")
        settings_action.triggered.connect(self.open_settings)
        
        file_menu.addSeparator()
        
        exit_action = file_menu.addAction('Exit')
        exit_action.triggered.connect(self.close)
        
        # # Show the window
        # self.show()
    
        
    def get_mysql_bin(self):
        """Return (mysqldump_path, mysql_path) using centralised path resolution."""
        paths = get_mysql_paths()
        bin_dir = os.path.dirname(paths["bin"])  # …/mysql/bin

        mysqldump = os.path.join(bin_dir, "mysqldump.exe")
        mysql_cli = os.path.join(bin_dir, "mysql.exe")

        if not os.path.exists(mysqldump):
            raise RuntimeError(f"mysqldump.exe not found at:\n{mysqldump}")
        if not os.path.exists(mysql_cli):
            raise RuntimeError(f"mysql.exe not found at:\n{mysql_cli}")

        return mysqldump, mysql_cli


    def backup_database(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Backup Database",
            "chicken_shop_backup.sql",
            "SQL Files (*.sql)"
        )
        if not file_path:
            return

        try:
            mysqldump, _ = self.get_mysql_bin()

            cmd = [
                mysqldump,
                "-h", "127.0.0.1",
                "--protocol=tcp",
                "-u", Config.MYSQL_USER,
                "--routines",
                "--events",
                "--single-transaction",
                Config.MYSQL_DATABASE
            ]

            result = subprocess.run(
                cmd,
                stdout=open(file_path, "w", encoding="utf-8"),
                stderr=subprocess.PIPE,
                text=True
            )

            if result.returncode != 0:
                raise RuntimeError(result.stderr)

            QMessageBox.information(
                self,
                "Backup Successful",
                "Backup created successfully."
            )

        except Exception as e:
            QMessageBox.critical(self, "Backup Failed", str(e))


    def restore_database(self):
        confirm = QMessageBox.warning(
            self,
            "Restore Database",
            "⚠ THIS WILL DELETE ALL CURRENT DATA ⚠\n\nContinue?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm != QMessageBox.Yes:
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Restore Database",
            "",
            "SQL Files (*.sql)"
        )
        if not file_path:
            return

        try:
            _, mysql = self.get_mysql_bin()

            cmd = [
                mysql,
                "-h", "127.0.0.1",
                "--protocol=tcp",
                "-u", Config.MYSQL_USER,
                Config.MYSQL_DATABASE
            ]

            result = subprocess.run(
                cmd,
                stdin=open(file_path, "r", encoding="utf-8"),
                stderr=subprocess.PIPE,
                text=True
            )

            if result.returncode != 0:
                raise RuntimeError(result.stderr)

            QMessageBox.information(
                self,
                "Restore Successful",
                "Database restored.\nPlease restart the application."
            )

        except Exception as e:
            QMessageBox.critical(self, "Restore Failed", str(e))
            
    def open_settings(self):
        dialog = SettingsDialog(self)
        dialog.exec_()
            
