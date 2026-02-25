from PyQt5.QtWidgets import (QVBoxLayout, 
                            QLineEdit,
                             QComboBox,QDoubleSpinBox, QMessageBox,
                             QFormLayout,QDialog,
                             QDialogButtonBox)
from ui.utils import setup_auto_select, setup_form_navigation


class ProductEditDialog(QDialog):
    def __init__(self, manager, product_id, parent=None):
        super().__init__(parent)
        self.manager = manager
        self.product_id = product_id
        self.product = manager.get_product(product_id)
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle(f"Edit Product - {self.product['name']}")
        self.setModal(True)
        layout = QVBoxLayout()
        
        # Product form
        product_form = QFormLayout()
        
        self.name_input = QLineEdit(self.product['name'])
        product_form.addRow("Name:", self.name_input)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(10000)
        self.price_input.setValue(float(self.product['price']))
        self.price_input.setPrefix("₹")
        product_form.addRow("Price:", self.price_input)
        
        self.unit_input = QLineEdit(self.product['unit'])
        product_form.addRow("Unit:", self.unit_input)
        
        self.category_input = QComboBox()
        self.category_input.addItems(["Chicken", "Eggs", "Feed", "Other"])
        self.category_input.setCurrentText(self.product['category'])
        product_form.addRow("Category:", self.category_input)
        
        layout.addLayout(product_form)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        
        # Auto-select on focus & Enter navigation
        ok_btn = button_box.button(QDialogButtonBox.Ok)
        form_fields = [self.name_input, self.price_input, self.unit_input, self.category_input]
        setup_auto_select(form_fields)
        setup_form_navigation(form_fields, ok_btn)
        self.name_input.setFocus()
    
    def accept(self):
        name = self.name_input.text()
        price = self.price_input.value()
        unit = self.unit_input.text()
        category = self.category_input.currentText()
        
        if not name or price <= 0:
            QMessageBox.warning(self, "Warning", "Please enter a product name and valid price.")
            return
        
        try:
            self.manager.update_product(self.product_id, name, price, unit, category)
            QMessageBox.information(self, "Success", "Product updated successfully.")
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update product: {str(e)}")
