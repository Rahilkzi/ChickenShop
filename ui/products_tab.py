from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QComboBox, QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView, 
                           )
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from ui.product_EditDialog import ProductEditDialog


class ProductsTab(QWidget):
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
        title = QLabel("Add New Product")
        title.setFont(QFont("Arial", 15, QFont.Bold))
        form_layout.addWidget(title)
        
        # Product form
        product_form = QFormLayout()
        
        self.name_input = QLineEdit()
        product_form.addRow("Name:", self.name_input)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(10000)
        self.price_input.setValue(0)
        self.price_input.setPrefix("₹")
        product_form.addRow("Price:", self.price_input)
        
        self.unit_input = QLineEdit()
        self.unit_input.setText("kg")
        product_form.addRow("Unit:", self.unit_input)
        
        self.category_input = QComboBox()
        self.category_input.addItems(["Chicken", "Eggs", "Feed", "Other"])
        product_form.addRow("Category:", self.category_input)
        
        form_font = QFont("Arial", 12)
        self.name_input.setFont(form_font)
        self.price_input.setFont(form_font)
        self.unit_input.setFont(form_font)
        self.category_input.setFont(form_font)

        
        form_layout.addLayout(product_form)
        
        # Submit button
        submit_btn = QPushButton("Add Product")
        submit_btn.clicked.connect(self.add_product)
        form_layout.addWidget(submit_btn)
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, 1)
        
        # Right side - product list
        list_widget = QWidget()
        list_layout = QVBoxLayout()
        
        list_title = QLabel("Products")
        list_title.setFont(QFont("Arial", 15, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Products")
        refresh_btn.clicked.connect(self.refresh_products)
        list_layout.addWidget(refresh_btn)
        
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(6)
        self.products_table.setHorizontalHeaderLabels(["ID", "Name", "Price", "Unit", "Category", "Actions"])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        list_layout.addWidget(self.products_table)
        
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget, 2)
        
        self.setLayout(layout)
        
             
        self.setFont(QFont("Arial", 12))
        self.products_table.setFont(QFont("Arial", 11))
        self.products_table.horizontalHeader().setFont(QFont("Arial", 12, QFont.Bold))
        self.products_table.verticalHeader().setDefaultSectionSize(32)
        
        
        self.refresh_products()
    
    def add_product(self):
        name = self.name_input.text()
        price = self.price_input.value()
        unit = self.unit_input.text()
        category = self.category_input.currentText()
        
        if not name or price <= 0:
            QMessageBox.warning(self, "Warning", "Please enter a product name and valid price.")
            return
        
        try:
            product_id = self.manager.add_product(name, price, unit, category)
            QMessageBox.information(self, "Success", f"Product added successfully! ID: {product_id}")
            
            # Clear form
            self.name_input.clear()
            self.price_input.setValue(0)
            
            # Refresh product list
            self.refresh_products()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add product: {str(e)}")
    
    def refresh_products(self):
        try:
            self.products_table.setRowCount(0)
            products = self.manager.get_products()
            
            for product in products:
                row = self.products_table.rowCount()
                self.products_table.insertRow(row)
                
                self.products_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
                self.products_table.setItem(row, 1, QTableWidgetItem(product['name']))
                self.products_table.setItem(row, 2, QTableWidgetItem("₹{:.2f}".format(product['price'])))
                self.products_table.setItem(row, 3, QTableWidgetItem(product['unit']))
                self.products_table.setItem(row, 4, QTableWidgetItem(product['category']))
                
                # Add edit and delete buttons
                btn_widget = QWidget()
                btn_layout = QHBoxLayout()
                btn_layout.setContentsMargins(0, 0, 0, 0)
                
                edit_btn = QPushButton("Edit")
                edit_btn.setFont(QFont("Arial", 11))
                edit_btn.clicked.connect(lambda checked, pid=product['id']: self.edit_product(pid))
                btn_layout.addWidget(edit_btn)
                
                delete_btn = QPushButton("Delete")
                delete_btn.setFont(QFont("Arial", 11))
                delete_btn.clicked.connect(lambda checked, pid=product['id']: self.delete_product(pid))
                btn_layout.addWidget(delete_btn)
                
                btn_widget.setLayout(btn_layout)
                self.products_table.setCellWidget(row, 5, btn_widget)
            
            self.products_table.sortItems(0, Qt.AscendingOrder)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load products: {str(e)}")
    
    def edit_product(self, product_id):
        product = self.manager.get_product(product_id)
        if not product:
            return
        
        dialog = ProductEditDialog(self.manager, product_id, self)
        if dialog.exec_():
            self.refresh_products()
    
    def delete_product(self, product_id):
        reply = QMessageBox.question(self, "Confirm Delete", 
                                   "Are you sure you want to delete this product?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                self.manager.delete_product(product_id)
                QMessageBox.information(self, "Success", "Product deleted successfully.")
                self.refresh_products()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete product: {str(e)}")
