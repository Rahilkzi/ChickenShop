from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QComboBox, QDateEdit, QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView
                           )
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QFont



class ExpensesTab(QWidget):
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
        title = QLabel("Add Expense")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        form_layout.addWidget(title)
        
        # Expense form
        expense_form = QFormLayout()
        
        self.type_input = QComboBox()
        self.type_input.addItems(["Rent", "Utilities", "Salaries", "Maintenance", "Transport", "Other"])
        expense_form.addRow("Type:", self.type_input)
        
        self.description_input = QLineEdit()
        expense_form.addRow("Description:", self.description_input)
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(100000)
        self.amount_input.setValue(0)
        self.amount_input.setPrefix("₹")
        expense_form.addRow("Amount:", self.amount_input)
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        expense_form.addRow("Date:", self.date_input)
        
        form_layout.addLayout(expense_form)
        
        # Submit button
        submit_btn = QPushButton("Record Expense")
        submit_btn.clicked.connect(self.record_expense)
        form_layout.addWidget(submit_btn)
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, 1)
        
        # Right side - expenses list
        list_widget = QWidget()
        list_layout = QVBoxLayout()
        
        list_title = QLabel("Expenses")
        list_title.setFont(QFont("Arial", 14, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Expenses")
        refresh_btn.clicked.connect(self.refresh_expenses)
        list_layout.addWidget(refresh_btn)
        
        self.expenses_table = QTableWidget()
        self.expenses_table.setColumnCount(5)
        self.expenses_table.setHorizontalHeaderLabels(["ID", "Date", "Type", "Description", "Amount"])
        self.expenses_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        list_layout.addWidget(self.expenses_table)
        
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget, 2)
        
        self.setLayout(layout)
        
        self.refresh_expenses()
    
    def record_expense(self):
        expense_type = self.type_input.currentText()
        description = self.description_input.text()
        amount = self.amount_input.value()
        date = self.date_input.date().toString("yyyy-MM-dd")
        
        if amount <= 0:
            QMessageBox.warning(self, "Warning", "Please enter a valid amount.")
            return
        
        try:
            expense_id = self.manager.add_expense(expense_type, description, amount, date)
            QMessageBox.information(self, "Success", f"Expense recorded successfully! ID: {expense_id}")
            
            # Clear form
            self.description_input.clear()
            self.amount_input.setValue(0)
            
            self.refresh_expenses()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record expense: {str(e)}")
    
    def refresh_expenses(self):
        try:
            self.expenses_table.setRowCount(0)
            expenses = self.manager.get_expenses()
            
            for expense in expenses:
                row = self.expenses_table.rowCount()
                self.expenses_table.insertRow(row)
                
                self.expenses_table.setItem(row, 0, QTableWidgetItem(str(expense['id'])))
                self.expenses_table.setItem(row, 1, QTableWidgetItem(str(expense['date'])))
                self.expenses_table.setItem(row, 2, QTableWidgetItem(expense['type']))
                self.expenses_table.setItem(row, 3, QTableWidgetItem(expense['description']))
                self.expenses_table.setItem(row, 4, QTableWidgetItem("₹{:.2f}".format(expense['amount'])))
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load expenses: {str(e)}")
