from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QComboBox, QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView, QSplitter, QGroupBox
                           )
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from ui.utils import centered_item, setup_auto_select, setup_form_navigation
from ui.product_EditDialog import ProductEditDialog


class ProductsTab(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QHBoxLayout()
        splitter = QSplitter(Qt.Horizontal)
        
        # Left side - form
        form_widget = QWidget()
        form_layout = QVBoxLayout()
        
        # Left side - form
        form_widget = QWidget()
        form_layout = QVBoxLayout()
        
        # Group Box
        group_box = QGroupBox("Add New Product")
        group_layout = QVBoxLayout()
        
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
        
        # fonts removed to use global style
        group_layout.addLayout(product_form)
        
        # Submit button
        submit_btn = QPushButton("Save Product")
        submit_btn.setMinimumHeight(40)
        submit_btn.clicked.connect(self.add_product)
        group_layout.addWidget(submit_btn)
        
        group_box.setLayout(group_layout)
        form_layout.addWidget(group_box)
        
        # Spacer
        form_layout.addStretch()
        
        form_widget.setLayout(form_layout)
        splitter.addWidget(form_widget)
        
        # Right side - product list
        list_widget = QWidget()
        list_layout = QVBoxLayout()
        
        list_title = QLabel("Products")
        list_title.setFont(QFont("Arial", 18, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Products")
        refresh_btn.clicked.connect(self.refresh_products)
        list_layout.addWidget(refresh_btn)
        
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(6)
        self.products_table.setHorizontalHeaderLabels(["Name", "Price", "Unit", "Category", "Edit", "Delete"])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        list_layout.addWidget(self.products_table)
        
        list_widget.setLayout(list_layout)
        splitter.addWidget(list_widget)
        
        # Set initial stretch factors
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        layout.addWidget(splitter)
        
        self.setLayout(layout)
        
             
        # self.setFont(QFont("Arial", 15))
        # self.products_table.setFont(QFont("Arial", 14))
        # self.products_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.products_table.verticalHeader().setDefaultSectionSize(32)
        
        # Auto-select on focus & Enter navigation
        form_fields = [self.name_input, self.price_input, self.unit_input, self.category_input]
        setup_auto_select(form_fields)
        setup_form_navigation(form_fields, submit_btn)
        
        self.refresh_products()
        self.name_input.setFocus()
    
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
                
                self.products_table.setItem(row, 0, centered_item(product['name']))
                self.products_table.setItem(row, 1, centered_item("₹{:.2f}".format(product['price'])))
                self.products_table.setItem(row, 2, centered_item(product['unit']))
                self.products_table.setItem(row, 3, centered_item(product['category']))
                
                # Add edit and delete buttons
                
                edit_btn = QPushButton("Edit")
                # edit_btn.setFont(QFont("Arial", 14)) # Removed for global style
                edit_btn.clicked.connect(lambda checked, pid=product['id']: self.edit_product(pid))
                self.products_table.setCellWidget(row, 4, edit_btn)

                
                delete_btn = QPushButton("Delete")
                delete_btn.setProperty("danger", True)
                # delete_btn.setFont(QFont("Arial", 14)) # Removed previously
                delete_btn.clicked.connect(lambda checked, pid=product['id']: self.delete_product(pid))
                self.products_table.setCellWidget(row, 5, delete_btn)
              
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
