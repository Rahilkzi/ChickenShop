from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QLabel, QLineEdit, QTextEdit,
                             QComboBox, QMessageBox,
                             QFormLayout, QHeaderView
                             )

from PyQt5.QtGui import QFont

from ui.credit_PaymentDialog import CreditPaymentDialog


class CustomersTab(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QHBoxLayout()
        
        # Left side - form
        form_widget = QWidget()
        form_layout = QVBoxLayout()
        
        # Title
        title = QLabel("Add New Customer")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        form_layout.addWidget(title)
        
        # Customer form
        customer_form = QFormLayout()
        
        self.name_input = QLineEdit()
        customer_form.addRow("Name:", self.name_input)
        
        self.phone_input = QLineEdit()
        customer_form.addRow("Phone:", self.phone_input)
        
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(80)
        customer_form.addRow("Address:", self.address_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Regular", "Fixed"])
        customer_form.addRow("Type:", self.type_combo)
        
        form_layout.addLayout(customer_form)
        
        # Submit button
        submit_btn = QPushButton("Add Customer")
        submit_btn.clicked.connect(self.add_customer)
        form_layout.addWidget(submit_btn)
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, 1)
        
        # Right side - customer list
        list_widget = QWidget()
        list_layout = QVBoxLayout()        
        list_title = QLabel("Customers")
        list_title.setFont(QFont("Arial", 14, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Customers")
        refresh_btn.clicked.connect(self.refresh_customers)
        list_layout.addWidget(refresh_btn)
        
        # Customer table
        self.customers_table = QTableWidget()
        self.customers_table.setColumnCount(6)
        self.customers_table.setHorizontalHeaderLabels(["ID", "Name", "Phone", "Type", "Credit Balance", "Actions"])
        self.customers_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        list_layout.addWidget(self.customers_table)
        
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget, 2)
        
        self.setLayout(layout)
        
        self.refresh_customers()
    
    def add_customer(self):
        name = self.name_input.text()
        phone = self.phone_input.text()
        address = self.address_input.toPlainText()
        customer_type = self.type_combo.currentText()
        
        if not name:
            QMessageBox.warning(self, "Warning", "Please enter a customer name.")
            return
        
        try:
            customer_id = self.manager.add_customer(name, phone, address, customer_type)
            QMessageBox.information(self, "Success", f"Customer added successfully! ID: {customer_id}")
            
            # Clear form
            self.name_input.clear()
            self.phone_input.clear()
            self.address_input.clear()
            
            self.refresh_customers()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add customer: {str(e)}")
    
    def refresh_customers(self):
        try:
            self.customers_table.setRowCount(0)
            customers = self.manager.get_customers()
            
            for customer in customers:
                row = self.customers_table.rowCount()
                self.customers_table.insertRow(row)
                
                self.customers_table.setItem(row, 0, QTableWidgetItem(str(customer['id'])))
                self.customers_table.setItem(row, 1, QTableWidgetItem(customer['name']))
                self.customers_table.setItem(row, 2, QTableWidgetItem(customer['phone']))
                self.customers_table.setItem(row, 3, QTableWidgetItem(customer['type']))
                self.customers_table.setItem(row, 4, QTableWidgetItem("₹{:.2f}".format(customer['credit_balance'])))
                
                # Add payment button
                payment_btn = QPushButton("Receive Payment")
                payment_btn.clicked.connect(lambda checked, cid=customer['id']: self.receive_payment(cid))
                self.customers_table.setCellWidget(row, 5, payment_btn)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load customers: {str(e)}")
    
    def receive_payment(self, customer_id):
        dialog = CreditPaymentDialog(self.manager, customer_id, self)
        if dialog.exec_():
            self.refresh_customers()
