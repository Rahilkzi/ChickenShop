from PyQt5.QtWidgets import (QVBoxLayout,  QLabel, 
                            QDateEdit, QDoubleSpinBox, QMessageBox,
                             QFormLayout, QDialog,
                             QDialogButtonBox)
from PyQt5.QtCore import QDate
from ui.utils import setup_auto_select, setup_form_navigation



class CreditPaymentDialog(QDialog):
    def __init__(self, manager, customer_id, parent=None):
        super().__init__(parent)
        self.manager = manager
        self.customer_id = customer_id
        self.customer = manager.get_customer(customer_id)
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle(f"Credit Payment - {self.customer['name']}")
        self.setModal(True)
        layout = QVBoxLayout()
        
        # Customer info
        info_layout = QFormLayout()
        self.balance_label = QLabel("₹{:.2f}".format(self.customer['credit_balance']))
        info_layout.addRow("Current Balance:", self.balance_label)
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(self.customer['credit_balance'])
        self.amount_input.setValue(self.customer['credit_balance'])
        self.amount_input.setPrefix("₹")
        info_layout.addRow("Payment Amount:", self.amount_input)
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        info_layout.addRow("Payment Date:", self.date_input)
        
        layout.addLayout(info_layout)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        
        # Auto-select on focus & Enter navigation
        ok_btn = button_box.button(QDialogButtonBox.Ok)
        form_fields = [self.amount_input, self.date_input]
        setup_auto_select(form_fields)
        setup_form_navigation(form_fields, ok_btn)
        self.amount_input.setFocus()
    
    def accept(self):
        amount = self.amount_input.value()
        date = self.date_input.date().toString("yyyy-MM-dd")
        
        if amount <= 0:
            QMessageBox.warning(self, "Error", "Payment amount must be greater than zero.")
            return
        
        if self.manager.add_credit_payment(self.customer_id, amount, date):
            QMessageBox.information(self, "Success", "Payment recorded successfully.")
            super().accept()
        else:
            QMessageBox.warning(self, "Error", "Failed to record payment.")

