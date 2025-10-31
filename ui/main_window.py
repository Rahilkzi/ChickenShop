import sys
from manager import ChickenShopManagement
from PyQt5.QtWidgets import (QMainWindow, QTabWidget, QMessageBox)


from ui.dashboard_tab import DashboardTab
from ui.sales_tab import SalesTab
from ui.customers_tab import CustomersTab
from ui.employes_tab import EmployeesTab
from ui.feed_tab import FeedTab
from ui.mortality_tab import MortalityTab
from ui.products_tab import ProductsTab
from ui.reports_tab import ReportsTab
from ui.expenses_tab import ExpensesTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        try:
            self.manager = ChickenShopManagement()
            self.initUI()
        except Exception as e:
            QMessageBox.critical(None, "Database Error", 
                               f"Failed to connect to MySQL database:\n{str(e)}\n\n"
                               "Please ensure MySQL is running and check your database configuration.")
            sys.exit(1)
        
    def initUI(self):
        self.setWindowTitle("Chicken Shop Management System - MySQL")
        self.setGeometry(100, 100, 1200, 800)
        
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
        
        exit_action = file_menu.addAction('Exit')
        exit_action.triggered.connect(self.close)
        
        # # Show the window
        # self.show()
