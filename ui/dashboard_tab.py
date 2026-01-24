from PyQt5.QtWidgets import (QWidget, QVBoxLayout, 
                             QPushButton, QLabel,
                             QMessageBox, QGroupBox,
                             QGridLayout)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

class DashboardTab(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()

        # Title
        title = QLabel("Dashboard Summary")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        layout.addWidget(title)

        # Refresh button
        refresh_btn = QPushButton("Refresh Dashboard")
        refresh_btn.setFont(QFont("Arial", 15))
        refresh_btn.clicked.connect(self.refresh_data)
        layout.addWidget(refresh_btn)

        # Dashboard cards
        grid = QGridLayout()
        grid.setSpacing(15)

        self.cards = {}
        card_data = [
            ("Today's Sales", "today_sales", 0, 0),
            ("Today's Expenses", "today_expenses", 0, 1),
            ("Today's Profit", "today_profit", 0, 2),
            ("Total Customers", "total_customers", 1, 0),
            ("Total Employees", "total_employees", 1, 1),
            ("Total Credit Due", "total_credit_due", 1, 2),
            ("Month's Sales", "month_sales", 2, 0),
            ("Month's Expenses", "month_expenses", 2, 1),
            ("Month's Profit", "month_profit", 2, 2),
        ]

        for label, key, row, col in card_data:
            card = QGroupBox(label)
            card.setFont(QFont("Arial", 12, QFont.Bold))

            card_layout = QVBoxLayout()

            value_label = QLabel("0")
            value_label.setFont(QFont("Arial", 22, QFont.Bold))
            value_label.setAlignment(Qt.AlignCenter)

            card_layout.addWidget(value_label)
            card.setLayout(card_layout)

            grid.addWidget(card, row, col)
            self.cards[key] = value_label

        layout.addLayout(grid)
        self.setLayout(layout)

        # Global font for tab
        self.setFont(QFont("Arial", 15))

        # Initial data load
        self.refresh_data()
    
    def refresh_data(self):
        try:
            summary = self.manager.get_dashboard_summary()
            for key, value in summary.items():
                if key in ["today_sales", "today_expenses", "today_profit", "total_credit_due", 
                          "month_sales", "month_expenses", "month_profit"]:
                    self.cards[key].setText("₹{:.2f}".format(value))
                else:
                    self.cards[key].setText(str(value))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load dashboard data: {str(e)}")
