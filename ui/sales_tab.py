from PyQt5.QtWidgets import ( QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, QLabel,
                             QComboBox,QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView, 
                            )
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from ui.utils import centered_item

class SalesTab(QWidget):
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
        
        # Title
        title = QLabel("Add New Sale")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        form_layout.addWidget(title)
        
        # Refresh customers button
        refresh_customers_btn = QPushButton("Refresh Customers")
        refresh_customers_btn.clicked.connect(self.refresh_customers)
        form_layout.addWidget(refresh_customers_btn)
        
        # Customer selection
        form_layout.addWidget(QLabel("Customer:"))
        self.customer_combo = QComboBox()
        self.customer_combo.addItem("Walk-in Customer", 0)
        self.refresh_customers()
        form_layout.addWidget(self.customer_combo)
        
        
        # Items form
        form_layout.addWidget(QLabel("Items:"))
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(4)
        self.items_table.setHorizontalHeaderLabels(["Product", "Quantity", "Unit Price", "Total"])
        # self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        header = self.items_table.horizontalHeader()


        header.setSectionResizeMode(0, QHeaderView.Stretch)          # Product
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents) # Quantity
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents) # Unit Price
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents) # Total

        
                
        self.items_table.setWordWrap(False)
        self.items_table.setTextElideMode(Qt.ElideRight)
        self.items_table.setFont(QFont("Arial", 14))
        self.items_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.items_table.verticalHeader().setDefaultSectionSize(32)

        form_layout.addWidget(self.items_table)
        
        # Add item button
        add_item_btn = QPushButton("Add Item")
        add_item_btn.clicked.connect(self.add_item_row)
        form_layout.addWidget(add_item_btn)
        
        # Payment details
        form_layout.addWidget(QLabel("Payment Details:"))
        
        payment_layout = QFormLayout()
        self.payment_method = QComboBox()
        self.payment_method.addItems(["Cash", "Card", "Mobile Payment"])
        self.payment_method.currentTextChanged.connect(self.on_payment_method_changed)
        payment_layout.addRow("Method:", self.payment_method)
        
        self.paid_amount = QDoubleSpinBox()
        self.paid_amount.setMaximum(100000)
        self.paid_amount.setValue(0)
        self.paid_amount.setPrefix("₹")
        self.paid_amount.valueChanged.connect(self.on_paid_amount_changed)
        payment_layout.addRow("Paid Amount:", self.paid_amount)
        
        self.due_amount_label = QLabel("₹0.00")
        payment_layout.addRow("Due Amount:", self.due_amount_label)
        
        form_layout.addLayout(payment_layout)
        
        # Total amount
        self.total_label = QLabel("Total: ₹0.00")
        form_layout.addWidget(self.total_label)
        
        # Submit button
        submit_btn = QPushButton("Record Sale")
        submit_btn.clicked.connect(self.record_sale)
        form_layout.addWidget(submit_btn)
        
        
        
        form_widget.setLayout(form_layout)
        
        form_font = QFont("Arial", 15)

        self.customer_combo.setFont(form_font)
        self.payment_method.setFont(form_font)
        self.paid_amount.setFont(form_font)
        self.due_amount_label.setFont(QFont("Arial", 15, QFont.Bold))
        self.total_label.setFont(QFont("Arial", 15, QFont.Bold))

        layout.addWidget(form_widget, 2)
        
        # Right side - recent sales
        sales_widget = QWidget()
        sales_layout = QVBoxLayout()
        
        sales_title = QLabel("Recent Sales")
        sales_title.setFont(QFont("Arial", 18, QFont.Bold))
        sales_layout.addWidget(sales_title)
        
        # Refresh sales button
        refresh_sales_btn = QPushButton("Refresh Sales")
        refresh_sales_btn.clicked.connect(self.update_recent_sales)
        sales_layout.addWidget(refresh_sales_btn)
        
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(6)
        self.sales_table.setHorizontalHeaderLabels(["Date", "Customer", "Amount", "Paid", "Due", "Delete"])
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.sales_table.setFont(QFont("Arial", 14))
        self.sales_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.sales_table.verticalHeader().setDefaultSectionSize(32)

        sales_layout.addWidget(self.sales_table)
        
        sales_widget.setLayout(sales_layout)
        layout.addWidget(sales_widget, 3)
        
        self.setLayout(layout)
        
        # Add initial item row
        self.add_item_row()
        self.update_recent_sales()
    
    def refresh_customers(self):
        self.customer_combo.clear()
        self.customer_combo.addItem("Walk-in Customer", 0)
        customers = self.manager.get_customers()
        for customer in customers:
            self.customer_combo.addItem(customer['name'], customer['id'])
    
    def add_item_row(self):
        row = self.items_table.rowCount()
        self.items_table.insertRow(row)
        
        product_combo = QComboBox()
        products = self.manager.get_products()
        for product in products:
            product_combo.addItem(f"{product['name']} (₹{product['price']}/{product['unit']})", product)
        product_combo.currentIndexChanged.connect(self.update_item_price)
        
        quantity_input = QDoubleSpinBox()
        quantity_input.setMaximum(10000)
        quantity_input.setValue(1)
        quantity_input.valueChanged.connect(self.update_item_total)
        
        price_input = QDoubleSpinBox()
        price_input.setMaximum(100000)
        price_input.setValue(0)
        price_input.setPrefix("₹")
        price_input.valueChanged.connect(self.update_item_total)
        
        total_label = QLabel("₹0.00")
        
        self.items_table.setCellWidget(row, 0, product_combo)
        self.items_table.setCellWidget(row, 1, quantity_input)
        self.items_table.setCellWidget(row, 2, price_input)
        self.items_table.setCellWidget(row, 3, total_label)
        
        product_combo.setFont(QFont("Arial", 14))
        quantity_input.setFont(QFont("Arial", 14))
        price_input.setFont(QFont("Arial", 14))
        total_label.setFont(QFont("Arial", 14))

        
        # Set the price based on the selected product
        if product_combo.count() > 0:
            product = product_combo.currentData()
            price_input.setValue(product['price'])
    
    def update_item_price(self):
        sender = self.sender()
        if not sender:
            return
        
        row = self.get_widget_row(sender)
        if row is None:
            return
        
        product_combo = self.items_table.cellWidget(row, 0)
        price_input = self.items_table.cellWidget(row, 2)
        
        product = product_combo.currentData()
        if product:
            price_input.setValue(product['price'])
    
    def update_item_total(self):
        sender = self.sender()
        if not sender:
            return
        
        row = self.get_widget_row(sender)
        if row is None:
            return
        
        quantity_input = self.items_table.cellWidget(row, 1)
        price_input = self.items_table.cellWidget(row, 2)
        total_label = self.items_table.cellWidget(row, 3)
        
        quantity = quantity_input.value()
        price = price_input.value()
        total = quantity * price
        
        total_label.setText("₹{:.2f}".format(total))
        self.update_total()
    
    def get_widget_row(self, widget):
        for row in range(self.items_table.rowCount()):
            for col in range(self.items_table.columnCount()):
                if self.items_table.cellWidget(row, col) == widget:
                    return row
        return None
    
    def update_total(self):
        total = 0
        for row in range(self.items_table.rowCount()):
            total_label = self.items_table.cellWidget(row, 3)
            total_text = total_label.text().replace("₹", "").replace(",", "")
            try:
                total += float(total_text)
            except ValueError:
                pass
        
        self.total_label.setText("Total: ₹{:.2f}".format(total))
        self.on_paid_amount_changed()
    
    def on_paid_amount_changed(self):
        total_text = self.total_label.text().replace("Total: ₹", "").replace(",", "")
        try:
            total = float(total_text)
            paid = self.paid_amount.value()
            due = max(0, total - paid)
            self.due_amount_label.setText("₹{:.2f}".format(due))
        except ValueError:
            self.due_amount_label.setText("₹0.00")
    
    def on_payment_method_changed(self, method):
        if method == "Cash":
            self.paid_amount.setValue(float(self.total_label.text().replace("Total: ₹", "").replace(",", "")))
            self.paid_amount.setEnabled(False)
        else:
            self.paid_amount.setEnabled(True)
    
    def record_sale(self):
        # Get items
        items = []
        for row in range(self.items_table.rowCount()):
            product_combo = self.items_table.cellWidget(row, 0)
            quantity_input = self.items_table.cellWidget(row, 1)
            price_input = self.items_table.cellWidget(row, 2)
            
            product = product_combo.currentData()
            quantity = quantity_input.value()
            price = price_input.value()
            
            if product and quantity > 0 and price >= 0:
                items.append({
                    'name': product['name'],
                    'quantity': quantity,
                    'price': price,
                    'unit': product['unit']
                })
        
        if not items:
            QMessageBox.warning(self, "Warning", "Please add at least one item to the sale.")
            return
        
        total_amount = sum(item['quantity'] * item['price'] for item in items)
        paid_amount = self.paid_amount.value()
        payment_method = self.payment_method.currentText()
        customer_id = self.customer_combo.currentData()
        
        # Record sale
        try:
            sale_id = self.manager.add_sale(customer_id, items, total_amount, paid_amount, payment_method)
            
            # Update customer credit if applicable
            if customer_id and customer_id != 0 and paid_amount < total_amount:
                due_amount = total_amount - paid_amount
                success, new_balance = self.manager.update_customer_credit(customer_id, due_amount)
                
                if success:
                    message = f"Sale recorded successfully!\nInvoice #{sale_id}\nCustomer's new credit balance: ₹{new_balance:.2f}"
                else:
                    message = f"Sale recorded but failed to update customer credit.\nInvoice #{sale_id}"
                
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.information(self, "Success", f"Sale recorded successfully!\nInvoice #{sale_id}")
                    
            # Clear form
            self.items_table.setRowCount(0)
            self.add_item_row()
            self.paid_amount.setValue(0)
            self.update_recent_sales()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record sale: {str(e)}")
    
    def update_recent_sales(self):
        self.sales_table.setRowCount(0)
        recent_sales = self.manager.get_sales(10)
        
        for sale in recent_sales:
            row = self.sales_table.rowCount()
            self.sales_table.insertRow(row)
            
            customer_name = sale['customer_name'] if sale['customer_name'] else "Walk-in"
            
            self.sales_table.setItem(row, 0, centered_item(sale['date'].strftime('%Y-%m-%d')))
            self.sales_table.setItem(row, 1, centered_item(customer_name))
            self.sales_table.setItem(row, 2, centered_item("₹{:.2f}".format(sale['total_amount'])))
            self.sales_table.setItem(row, 3, centered_item("₹{:.2f}".format(sale['paid_amount'])))
            self.sales_table.setItem(row, 4, centered_item("₹{:.2f}".format(sale['due_amount'])))
            
            delete_btn = QPushButton("Delete")
            delete_btn.clicked.connect(
                lambda _, cid=sale["id"]: self.delete_sale(cid)
            )
            self.sales_table.setCellWidget(row, 5, delete_btn)
                        
        self.sales_table.sortItems(0, Qt.AscendingOrder)
        
    def delete_sale(self, sale_id):
        reply = QMessageBox.warning(
            self,
            "Delete Sale",
            "Are you sure you want to delete this sale?\n\n"
            "This action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        success, error = self.manager.delete_sale(sale_id)

        if success:
            QMessageBox.information(self, "Deleted", "Sale deleted successfully.")
            self.update_recent_sales()
        else:
            QMessageBox.critical(self, "Cannot Delete", error)


