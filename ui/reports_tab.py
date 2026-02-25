from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, QLabel,
                             QComboBox, QDateEdit, QSpinBox, QMessageBox,
                             QHeaderView
                             )
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from datetime import datetime

from ui.utils import centered_item


class ReportsTab(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        self.setFont(QFont("Arial", 15))

        
        # Title
        title = QLabel("Reports")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        layout.addWidget(title)
        
        # Report type selection
        report_layout = QHBoxLayout()
        report_layout.addWidget(QLabel("Report Type:"))
        
        self.report_type = QComboBox()
        self.report_type.addItems(["Daily Report", "Monthly Report"])
        report_layout.addWidget(self.report_type)
        
        # Date selection
        report_layout.addWidget(QLabel("Date:"))
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        report_layout.addWidget(self.date_input)
        
        # Month and year selection (hidden by default)
        self.month_input = QComboBox()
        self.month_input.addItems(["January", "February", "March", "April", "May", "June", 
                                  "July", "August", "September", "October", "November", "December"])
        self.month_input.setCurrentIndex(datetime.now().month - 1)
        self.month_input.hide()
        report_layout.addWidget(self.month_input)
        
        self.year_input = QSpinBox()
        self.year_input.setRange(2000, 2100)
        self.year_input.setValue(datetime.now().year)
        self.year_input.hide()
        report_layout.addWidget(self.year_input)
        
        # Generate button
        generate_btn = QPushButton("Generate Report")
        generate_btn.clicked.connect(self.generate_report)
        report_layout.addWidget(generate_btn)
        
        form_font = QFont("Arial", 12)

        self.report_type.setFont(form_font)
        self.date_input.setFont(form_font)
        self.month_input.setFont(form_font)
        self.year_input.setFont(form_font)
            
        
        layout.addLayout(report_layout)
        
        # Connect signal
        self.report_type.currentTextChanged.connect(self.on_report_type_changed)
        
        # Report display
        self.report_table = QTableWidget()
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.report_table)
        
        self.setLayout(layout)
        
        # self.report_table.setFont(QFont("Arial", 14))
        # self.report_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.report_table.verticalHeader().setDefaultSectionSize(32)

        
        # Set initial report type
        self.on_report_type_changed()
    
    def on_report_type_changed(self):
        if self.report_type.currentText() == "Daily Report":
            self.date_input.show()
            self.month_input.hide()
            self.year_input.hide()
        else:
            self.date_input.hide()
            self.month_input.show()
            self.year_input.show()
    
    def generate_report(self):
        try:
            if self.report_type.currentText() == "Daily Report":
                date = self.date_input.date().toString("yyyy-MM-dd")
                report = self.manager.generate_daily_report(date)
                
                self.report_table.setColumnCount(2)
                self.report_table.setHorizontalHeaderLabels(["Metric", "Value"])
                self.report_table.setRowCount(7)
                
                metrics = [
                    ("Date", report['date']),
                    ("Total Sales", "₹{:.2f}".format(report['total_sales'])),
                    ("Cash Sales", "₹{:.2f}".format(report['total_cash'])),
                    ("Credit Sales", "₹{:.2f}".format(report['total_credit'])),
                    ("Total Expenses", "₹{:.2f}".format(report['total_expenses'])),
                    ("Profit", "₹{:.2f}".format(report['profit'])),
                    ("Number of Sales", str(report['sales_count']))
                ]
                
                for row, (metric, value) in enumerate(metrics):
                    self.report_table.setItem(row, 0, QTableWidgetItem(metric))
                    self.report_table.setItem(row, 1, centered_item(value))
                    
            else:  # Monthly Report
                month = self.month_input.currentIndex() + 1
                year = self.year_input.value()
                report = self.manager.generate_monthly_report(year, month)
                
                self.report_table.setColumnCount(2)
                self.report_table.setHorizontalHeaderLabels(["Metric", "Value"])
                self.report_table.setRowCount(8)
                
                metrics = [
                    ("Month", f"{self.month_input.currentText()} {year}"),
                    ("Total Sales", "₹{:.2f}".format(report['total_sales'])),
                    ("Cash Sales", "₹{:.2f}".format(report['total_cash'])),
                    ("Credit Sales", "₹{:.2f}".format(report['total_credit'])),
                    ("Total Expenses", "₹{:.2f}".format(report['total_expenses'])),
                    ("Profit", "₹{:.2f}".format(report['profit'])),
                    ("Number of Sales", str(report['sales_count'])),
                    ("Number of Expenses", str(report['expenses_count']))
                ]
                
                for row, (metric, value) in enumerate(metrics):
                    self.report_table.setItem(row, 0, QTableWidgetItem(metric))
                    self.report_table.setItem(row, 1, centered_item(value))
                    
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate report: {str(e)}")
