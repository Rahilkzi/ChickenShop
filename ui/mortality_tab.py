from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QLabel, QLineEdit,
                             QDateEdit, QSpinBox, QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView, QGroupBox
                             )
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from ui.utils import (centered_item, aligned_item, setup_auto_select, setup_form_navigation)



class MortalityTab(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QHBoxLayout()
        self.setFont(QFont("Arial", 15))

        
        # Left side - form
        form_widget = QWidget()
        form_layout = QVBoxLayout()
        
        # Left side - form
        form_widget = QWidget()
        form_layout = QVBoxLayout()
        
        # Group Box
        group_box = QGroupBox("Add Mortality Record")
        group_layout = QVBoxLayout()
        
        # Mortality form
        mortality_form = QFormLayout()
        
        self.count_input = QSpinBox()
        self.count_input.setMaximum(10000)
        self.count_input.setValue(0)
        mortality_form.addRow("Number of Chickens:", self.count_input)
        
        self.reason_input = QLineEdit()
        mortality_form.addRow("Reason:", self.reason_input)
        
        self.loss_input = QDoubleSpinBox()
        self.loss_input.setMaximum(100000)
        self.loss_input.setValue(0)
        self.loss_input.setPrefix("₹")
        mortality_form.addRow("Loss Amount:", self.loss_input)
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        mortality_form.addRow("Date:", self.date_input)
        
        form_font = QFont("Arial", 15)
        # self.count_input.setFont(form_font) # Removed for global style
        # self.reason_input.setFont(form_font)
        # self.loss_input.setFont(form_font)
        # self.date_input.setFont(form_font)

        group_layout.addLayout(mortality_form)
        
        # Submit button
        submit_btn = QPushButton("Record Mortality")
        submit_btn.setMinimumHeight(40)
        submit_btn.clicked.connect(self.record_mortality)
        group_layout.addWidget(submit_btn)
        
        group_box.setLayout(group_layout)
        form_layout.addWidget(group_box)
        
        # Spacer
        form_layout.addStretch()
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, 1)
        
        # Right side - mortality records list
        list_widget = QWidget()
        list_layout = QVBoxLayout()
        
        list_title = QLabel("Mortality Records")
        list_title.setFont(QFont("Arial", 18, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Records")
        refresh_btn.clicked.connect(self.refresh_mortality_records)
        list_layout.addWidget(refresh_btn)
        
        self.mortality_table = QTableWidget()
        self.mortality_table.setColumnCount(5)
        self.mortality_table.setHorizontalHeaderLabels(["Date", "Count", "Reason", "Loss Amount", "Delete"])
        self.mortality_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        list_layout.addWidget(self.mortality_table)
        
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget, 2)
        
        self.setLayout(layout)
        # self.mortality_table.setFont(QFont("Arial", 14))
        # self.mortality_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.mortality_table.verticalHeader().setDefaultSectionSize(32)
        
        # Auto-select on focus & Enter navigation
        form_fields = [self.count_input, self.reason_input, self.loss_input, self.date_input]
        setup_auto_select(form_fields)
        setup_form_navigation(form_fields, submit_btn)
        
        self.refresh_mortality_records()
        self.count_input.setFocus()
        
    
    def record_mortality(self):
        count = self.count_input.value()
        reason = self.reason_input.text()
        loss_amount = self.loss_input.value()
        date = self.date_input.date().toString("yyyy-MM-dd")
        
        if count <= 0:
            QMessageBox.warning(self, "Warning", "Please enter a valid number of chickens.")
            return
        
        try:
            record_id = self.manager.add_mortality_record(date, count, reason, loss_amount)
            QMessageBox.information(self, "Success", f"Mortality recorded successfully! ID: {record_id}")
            
            # Clear form
            self.count_input.setValue(0)
            self.reason_input.clear()
            self.loss_input.setValue(0)
            
            self.refresh_mortality_records()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record mortality: {str(e)}")
    
    def refresh_mortality_records(self):
        try:
            self.mortality_table.setRowCount(0)
            records = self.manager.get_mortality_records()
            
            for record in records:
                row = self.mortality_table.rowCount()
                self.mortality_table.insertRow(row)
                
                self.mortality_table.setItem(row, 0, centered_item(str(record['date'])))
                self.mortality_table.setItem(row, 1, centered_item(str(record['count'])))
                self.mortality_table.setItem(row, 2, aligned_item(record['reason'], Qt.AlignLeft | Qt.AlignVCenter))
                self.mortality_table.setItem(row, 3, centered_item("₹{:.2f}".format(record['loss_amount'])))
                
                delete_btn = QPushButton("Delete") 
                delete_btn.setProperty("danger", True)
                delete_btn.clicked.connect(
                    lambda _, rid=record["id"]: self.delete_mortality_record(rid)
                )
                self.mortality_table.setCellWidget(row, 4, delete_btn)
                
            self.mortality_table.sortItems(0, Qt.AscendingOrder)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load mortality records: {str(e)}")
            
    def delete_mortality_record(self, record_id):
        confirm = QMessageBox.question(
            self,
            "Confirm Deletion",
            "Are you sure you want to delete this mortality and expense record?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            try:
                self.manager.delete_mortality_record(record_id)
                QMessageBox.information(self, "Success", "Mortality and expense record deleted successfully.")
                self.refresh_mortality_records()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete mortality record: {str(e)}")
