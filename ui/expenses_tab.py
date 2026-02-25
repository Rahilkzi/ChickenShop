from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QComboBox, QDateEdit, QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView, QGroupBox
                           )
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from ui.utils import (centered_item, aligned_item, date_item, setup_auto_select, setup_form_navigation)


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
        
        # Group Box
        group_box = QGroupBox("Record Expense")
        group_layout = QVBoxLayout()
        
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
        
        group_layout.addLayout(expense_form)
        
        # Submit button
        submit_btn = QPushButton("Save Expense")
        submit_btn.setMinimumHeight(40)
        submit_btn.clicked.connect(self.record_expense)
        group_layout.addWidget(submit_btn)
        
        group_box.setLayout(group_layout)
        form_layout.addWidget(group_box)
        
        # Spacer to push form up
        form_layout.addStretch()
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, 1)
        
        # Right side - expenses list
        list_widget = QWidget()
        list_layout = QVBoxLayout()
        
        list_title = QLabel("Expenses")
        list_title.setFont(QFont("Arial", 18, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Expenses")
        refresh_btn.clicked.connect(self.refresh_expenses)
        list_layout.addWidget(refresh_btn)
        
        self.expenses_table = QTableWidget()
        self.expenses_table.setColumnCount(5)
        self.expenses_table.setHorizontalHeaderLabels(["Date", "Type", "Description", "Amount", "Delete"])
        self.expenses_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        list_layout.addWidget(self.expenses_table)
        
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget, 2)
        
        self.setLayout(layout)

        self.setLayout(layout)

        # self.setFont(QFont("Arial", 15))
        # self.expenses_table.setFont(QFont("Arial", 14))
        # self.expenses_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.expenses_table.verticalHeader().setDefaultSectionSize(32)
        
        # Auto-select on focus & Enter navigation
        form_fields = [self.type_input, self.description_input, self.amount_input, self.date_input]
        setup_auto_select(form_fields)
        setup_form_navigation(form_fields, submit_btn)
        
        self.refresh_expenses()
        self.type_input.setFocus()
    
    def record_expense(self):
        feed_id = None
        mortality_id = None
        expense_type = self.type_input.currentText()
        description = self.description_input.text()
        amount = self.amount_input.value()
        date = self.date_input.date().toString("yyyy-MM-dd")
        
        if amount <= 0:
            QMessageBox.warning(self, "Warning", "Please enter a valid amount.")
            return
        
        try:
            expense_id = self.manager.add_expense(feed_id, mortality_id, expense_type, description, amount, date)
            QMessageBox.information(self, "Success", f"Expense recorded successfully! ID: {expense_id}")
            
            # Clear form
            self.description_input.clear()
            self.amount_input.setValue(0)
            
            self.refresh_expenses()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record expense: {str(e)}")
    
    def refresh_expenses(self):
        try:
            self.expenses_table.setSortingEnabled(False)
            self.expenses_table.setRowCount(0)
            expenses = self.manager.get_expenses()
            
            for expense in expenses:
                row = self.expenses_table.rowCount()
                self.expenses_table.insertRow(row)
        
                self.expenses_table.setItem(row, 0, date_item(expense['date']))
                self.expenses_table.setItem(row, 1, centered_item(expense['type']))
                self.expenses_table.setItem(row, 2, aligned_item(expense['description'], Qt.AlignLeft | Qt.AlignVCenter))
                self.expenses_table.setItem(row, 3, centered_item("₹{:.2f}".format(expense['amount'])))
                
                delete_btn = QPushButton("Delete")
                delete_btn.setProperty("danger", True)

                # Disable if system-linked
                if expense["feed_id"] is not None or expense["mortality_id"] is not None:
                    delete_btn.setEnabled(False)
                    delete_btn.setToolTip("System-linked expenses cannot be deleted")
                else:
                    delete_btn.clicked.connect(
                        lambda _, eid=expense["id"]: self.delete_expense(eid)
                    )

                self.expenses_table.setCellWidget(row, 4, delete_btn)

            self.expenses_table.setSortingEnabled(True)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load expenses: {str(e)}")
            
    def delete_expense(self, expense_id):
        confirm = QMessageBox.question(
            self,
            "Confirm Deletion",
            "Are you sure you want to delete this expense?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm == QMessageBox.Yes:
            try:
                success, message = self.manager.delete_expense(expense_id)

                if success:
                    QMessageBox.information(
                        self,
                        "Success",
                        "Expense deleted successfully."
                    )
                    self.refresh_expenses()
                else:
                    QMessageBox.warning(
                        self,
                        "Deletion Blocked",
                        message
                    )

            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Error",
                    f"Failed to delete expense: {str(e)}"
                )
