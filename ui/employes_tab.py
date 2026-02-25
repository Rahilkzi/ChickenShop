from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QLabel, QLineEdit, QTextEdit,
                             QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView, QGroupBox)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from ui.utils import centered_item, setup_auto_select, setup_form_navigation


class EmployeesTab(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QHBoxLayout()
        
        # Left side - form
        form_widget = QWidget()
        form_layout = QVBoxLayout()
        
        # Left side - form
        form_widget = QWidget()
        form_layout = QVBoxLayout()
        
        # Group Box
        group_box = QGroupBox("Add New Employee")
        group_layout = QVBoxLayout()
        
        # Employee form
        employee_form = QFormLayout()
        
        self.name_input = QLineEdit()
        employee_form.addRow("Name:", self.name_input)
        
        self.phone_input = QLineEdit()
        employee_form.addRow("Phone:", self.phone_input)
        
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(80)
        employee_form.addRow("Address:", self.address_input)
        
        self.position_input = QLineEdit()
        employee_form.addRow("Position:", self.position_input)
        
        self.salary_input = QDoubleSpinBox()
        self.salary_input.setMaximum(100000)
        self.salary_input.setValue(0)
        self.salary_input.setPrefix("₹")
        employee_form.addRow("Salary:", self.salary_input)
        
        group_layout.addLayout(employee_form)
        
        # Submit button
        submit_btn = QPushButton("Save Employee")
        submit_btn.setMinimumHeight(40)
        submit_btn.clicked.connect(self.add_employee)
        group_layout.addWidget(submit_btn)
        
        group_box.setLayout(group_layout)
        form_layout.addWidget(group_box)
        
        # Spacer
        form_layout.addStretch()
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, 1)
        
        # Right side - employee list
        list_widget = QWidget()
        list_layout = QVBoxLayout()
        
        list_title = QLabel("Employees")
        list_title.setFont(QFont("Arial", 18, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Employees")
        refresh_btn.clicked.connect(self.refresh_employees)
        list_layout.addWidget(refresh_btn)
        
        self.employees_table = QTableWidget()
        self.employees_table.setColumnCount(5)
        self.employees_table.setHorizontalHeaderLabels(["Name", "Phone", "Position", "Salary", "Delete"])
        self.employees_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        list_layout.addWidget(self.employees_table)
        
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget, 2)
        
        self.setLayout(layout)
        
        # self.setFont(QFont("Arial", 15))
        # self.employees_table.setFont(QFont("Arial", 14))
        # self.employees_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.employees_table.verticalHeader().setDefaultSectionSize(32)
        
        # Auto-select on focus & Enter navigation
        form_fields = [self.name_input, self.phone_input, self.address_input, self.position_input, self.salary_input]
        setup_auto_select(form_fields)
        setup_form_navigation(form_fields, submit_btn)
        
        self.refresh_employees()
        self.name_input.setFocus()
    
    def add_employee(self):
        name = self.name_input.text()
        phone = self.phone_input.text()
        address = self.address_input.toPlainText()
        position = self.position_input.text()
        salary = self.salary_input.value()
        
        if not name or not position:
            QMessageBox.warning(self, "Warning", "Please enter employee name and position.")
            return
        
        try:
            employee_id = self.manager.add_employee(name, phone, address, position, salary)
            QMessageBox.information(self, "Success", f"Employee added successfully! ID: {employee_id}")
            
            # Clear form
            self.name_input.clear()
            self.phone_input.clear()
            self.address_input.clear()
            self.position_input.clear()
            self.salary_input.setValue(0)
            
            self.refresh_employees()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add employee: {str(e)}")
    
    def refresh_employees(self):
        try:
            self.employees_table.setRowCount(0)
            employees = self.manager.get_employees()
            
            for employee in employees:
                row = self.employees_table.rowCount()
                self.employees_table.insertRow(row)
                
                
                self.employees_table.setItem(row, 0, centered_item(employee['name']))
                self.employees_table.setItem(row, 1, centered_item(employee['phone']))
                self.employees_table.setItem(row, 2, centered_item(employee['position']))
                self.employees_table.setItem(row, 3, centered_item("₹{:.2f}".format(employee['salary'])))
                
                delete_btn = QPushButton("Delete")
                delete_btn.setProperty("danger", True)
                delete_btn.clicked.connect(lambda checked, eid=employee['id']: self.delete_employee(eid))
                self.employees_table.setCellWidget(row, 4, delete_btn)
            self.employees_table.sortItems(0, Qt.AscendingOrder)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load employees: {str(e)}")
            
    def delete_employee(self, employee_id):
        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this employee?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            try:
                self.manager.delete_employee(employee_id)
                QMessageBox.information(self, "Success", "Employee deleted successfully.")
                self.refresh_employees()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete employee: {str(e)}")
                
            
