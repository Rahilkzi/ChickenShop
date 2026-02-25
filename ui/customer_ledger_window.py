from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QLabel, QHeaderView, QWidget)
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt
from ui.utils import centered_item
import datetime
from ui.credit_PaymentDialog import CreditPaymentDialog

class CustomerLedgerWindow(QDialog):
    def __init__(self, manager, customer_id, parent=None):
        super().__init__(parent)
        self.manager = manager
        self.customer_id = customer_id
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle("Customer Ledger")
        # self.setGeometry(100, 100, 1000, 700)
        self.resize(1100, 800)

        
        layout = QVBoxLayout()
        
        # Header with customer details
        customer = self.manager.get_customer(self.customer_id)
        if customer:
            header_layout = QVBoxLayout()
            name_label = QLabel(f"Ledger for: {customer['name']}")
            name_label.setFont(QFont("Arial", 16, QFont.Bold))
            header_layout.addWidget(name_label)
            
            self.details_label = QLabel(f"Phone: {customer['phone']} | Current Credit Balance: ₹{customer['credit_balance']}")
            # details_label.setFont(QFont("Arial", 12))
            header_layout.addWidget(self.details_label)
            
            layout.addLayout(header_layout)
        
        # Ledger Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Date", "Type", "Ref ID", "Debit (Bill)", "Credit (Paid)", "Balance"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        # self.table.setFont(QFont("Arial", 11))
        # self.table.horizontalHeader().setFont(QFont("Arial", 11, QFont.Bold))
        
        layout.addWidget(self.table)
        
        # Load Data
        self.load_data()
        
        # Close Button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        # close_btn.setFont(QFont("Arial", 11))
        
        btn_layout = QHBoxLayout()
        # Receive Payment Button
        pay_btn = QPushButton("Receive Payment")
        pay_btn.clicked.connect(self.receive_payment)
        btn_layout.addWidget(pay_btn)

        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def receive_payment(self):
        dialog = CreditPaymentDialog(self.manager, self.customer_id, self)
        if dialog.exec_():
            self.load_data()
            self.update_balance_display()

    def update_balance_display(self):
        customer = self.manager.get_customer(self.customer_id)
        if customer:
            self.details_label.setText(f"Phone: {customer['phone']} | Current Credit Balance: ₹{customer['credit_balance']}")
            
    def load_data(self):
        self.table.setRowCount(0)
        ledger = self.manager.get_customer_ledger(self.customer_id)
        
        for entry in ledger:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Format date
            date_str = entry['date'].strftime("%d-%m-%Y") if isinstance(entry['date'], (datetime.date, datetime.datetime)) else str(entry['date'])
            
            self.table.setItem(row, 0, centered_item(date_str))
            
            # Type and Details
            type_item = QTableWidgetItem(f"{entry['type']}\n{entry['details']}")
            type_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.table.setItem(row, 1, type_item)
            
            self.table.setItem(row, 2, centered_item(str(entry['ref_id'])))
            
            # Debit (Bill)
            debit_text = "₹{:.2f}".format(entry['debit']) if entry['debit'] > 0 else "-"
            debit_item = centered_item(debit_text)
            if entry['debit'] > 0:
                debit_item.setForeground(QColor("red"))
            self.table.setItem(row, 3, debit_item)
            
            # Credit (Paid)
            credit_text = "₹{:.2f}".format(entry['credit']) if entry['credit'] > 0 else "-"
            credit_item = centered_item(credit_text)
            if entry['credit'] > 0:
                credit_item.setForeground(QColor("green"))
            self.table.setItem(row, 4, credit_item)
            
            # Balance
            balance_item = centered_item("₹{:.2f}".format(entry['balance']))
            # balance_item.setFont(QFont("Arial", 11, QFont.Bold))
            self.table.setItem(row, 5, balance_item)
            
            self.table.setRowHeight(row, 50)
