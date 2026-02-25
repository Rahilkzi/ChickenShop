from PyQt5.QtWidgets import ( QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QDateEdit, QDoubleSpinBox, QMessageBox,
                             QFormLayout, QHeaderView,QComboBox, QGroupBox
                             )
from PyQt5.QtCore import (QDate, Qt)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from ui.utils import centered_item, date_item, setup_auto_select, setup_form_navigation

class FeedTab(QWidget):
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
        group_box = QGroupBox("Add Feed Purchase")
        group_layout = QVBoxLayout()
        
        # Feed form
        feed_form = QFormLayout()
        self.supplier_input = QComboBox()
        self.supplier_input.setEditable(False)
        self.default_supplier = "Shetye"
        self.supplier_input.addItems([
            self.default_supplier,
            "XYZ Traders",
            "Local Market"
        ])

        self.supplier_input.setCurrentText(self.default_supplier)

        feed_form.addRow("Supplier:", self.supplier_input)
        
        self.quantity_input = QDoubleSpinBox()
        self.quantity_input.setMaximum(10000)
        self.quantity_input.setValue(0)
        feed_form.addRow("Quantity (kg):", self.quantity_input)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(1000)
        self.price_input.setValue(0)
        self.price_input.setPrefix("₹")
        feed_form.addRow("Price per kg:", self.price_input)
        
        self.total_label = QLabel("₹0.00")
        feed_form.addRow("Total Amount:", self.total_label)
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        feed_form.addRow("Date:", self.date_input)
        
        form_font = QFont("Arial", 15)
        # self.supplier_input.setFont(form_font) # Removed to use global style
        # self.quantity_input.setFont(form_font)
        # self.price_input.setFont(form_font)
        # self.date_input.setFont(form_font)
        self.total_label.setFont(QFont("Arial", 12, QFont.Bold))
        
        group_layout.addLayout(feed_form)
        
        # Connect signals
        self.quantity_input.valueChanged.connect(self.update_total)
        self.price_input.valueChanged.connect(self.update_total)
        
        # Submit button
        submit_btn = QPushButton("Record Purchase")
        submit_btn.setMinimumHeight(40)
        submit_btn.clicked.connect(self.record_purchase)
        group_layout.addWidget(submit_btn)
        
        group_box.setLayout(group_layout)
        form_layout.addWidget(group_box)
        
        # Spacer
        form_layout.addStretch()
        
        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, 1)
        
        # Right side - feed purchases list
        list_widget = QWidget()
        list_layout = QVBoxLayout()
        
        list_title = QLabel("Feed Purchases")
        list_title.setFont(QFont("Arial", 18, QFont.Bold))
        list_layout.addWidget(list_title)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Purchases")
        refresh_btn.clicked.connect(self.refresh_feed_purchases)
        list_layout.addWidget(refresh_btn)
        
        self.feed_table = QTableWidget()
        self.feed_table.setColumnCount(6)
        self.feed_table.setHorizontalHeaderLabels(["Date", "Supplier", "Quantity", "Price/kg", "Total", "Delete"])
        self.feed_table.setSortingEnabled(True)
        self.feed_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.feed_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        # list_layout.addWidget(self.feed_table)
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget, 2)
        
        
        # Subtotal display
        table_container = QWidget()
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        table_layout.addWidget(self.feed_table)

        # ---- Sticky footer ----
        footer = QWidget()
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(12, 6, 12, 6)

        # Total Quantity Label
        self.qty_total_label = QLabel("Total Qty: 0.00 kg")
        self.qty_total_label.setFont(QFont("Arial", 12, QFont.Bold))
        
        # Subtotal Label
        footer_label = QLabel("Total Amount:")
        footer_label.setFont(QFont("Arial", 15, QFont.Bold))

        self.subtotal_value = QLabel("₹0.00")
        self.subtotal_value.setFont(QFont("Arial", 15, QFont.Bold))
        self.subtotal_value.setAlignment(Qt.AlignRight)

        footer_layout.addWidget(self.qty_total_label)
        footer_layout.addStretch()
        footer_layout.addWidget(footer_label)
        footer_layout.addWidget(self.subtotal_value)

        footer.setStyleSheet("""
            background-color: #2b2b2b;
            border-top: 1px solid #c0c0c0;
        """)

        table_layout.addWidget(footer)

        list_layout.addWidget(table_container)
        
        self.setLayout(layout)
        
        # self.setFont(QFont("Arial", 15))
        # self.feed_table.setFont(QFont("Arial", 14))
        # self.feed_table.horizontalHeader().setFont(QFont("Arial", 15, QFont.Bold))
        self.feed_table.verticalHeader().setDefaultSectionSize(32)
        
        # Auto-select on focus & Enter navigation
        form_fields = [self.supplier_input, self.quantity_input, self.price_input, self.date_input]
        setup_auto_select(form_fields)
        setup_form_navigation(form_fields, submit_btn)
        
        self.refresh_feed_purchases()
        self.supplier_input.setFocus()
    
    def update_total(self):
        quantity = self.quantity_input.value()
        price = self.price_input.value()
        total = quantity * price
        self.total_label.setText("₹{:.2f}".format(total))
        
    def make_numeric_item(self, text, value):
        item = QTableWidgetItem(text)
        item.setData(Qt.UserRole, value)   # real numeric value
        item.setTextAlignment(Qt.AlignCenter)
        return item

        
    
    def update_subtotal(self):
        total_qty = 0.0
        total_amount = 0.0

        for row in range(self.feed_table.rowCount()):
            # Quantity (Column 2)
            qty_item = self.feed_table.item(row, 2)
            if qty_item:
                val = qty_item.data(Qt.UserRole)
                if val is not None:
                    try:
                        total_qty += float(val)
                    except (ValueError, TypeError):
                        pass

            # Total Amount (Column 4)
            amt_item = self.feed_table.item(row, 4)
            if amt_item:
                val = amt_item.data(Qt.UserRole)
                if val is not None:
                    try:
                        total_amount += float(val)
                    except (ValueError, TypeError):
                        pass

        self.qty_total_label.setText(f"Total Qty: {total_qty:.2f} kg")
        self.subtotal_value.setText(f"₹{total_amount:.2f}")

        
    def record_purchase(self):
        supplier = self.supplier_input.currentText()
        quantity = self.quantity_input.value()
        price_per_unit = self.price_input.value()
        total_amount = quantity * price_per_unit
        date = self.date_input.date().toString("yyyy-MM-dd")
        
        if not supplier or quantity <= 0 or price_per_unit <= 0:
            QMessageBox.warning(self, "Warning", "Please fill all fields with valid values.")
            return
        
        try:
            purchase_id = self.manager.add_feed_purchase(supplier, quantity, price_per_unit, total_amount, date)
            QMessageBox.information(self, "Success", f"Feed purchase recorded successfully! ID: {purchase_id}")
            
            # Clear form
            # self.supplier_input.clear()
            self.supplier_input.setCurrentText(self.default_supplier)


            self.quantity_input.setValue(0)
            self.price_input.setValue(0)
            
            self.refresh_feed_purchases()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record purchase: {str(e)}")
        
    def refresh_feed_purchases(self):
        try:
            self.feed_table.setSortingEnabled(False)
            self.feed_table.setRowCount(0)

            purchases = self.manager.get_feed_purchases()

            for purchase in purchases:
                row = self.feed_table.rowCount()
                self.feed_table.insertRow(row)

                self.feed_table.setItem(row, 0, date_item(purchase['date']))
                self.feed_table.setItem(row, 1, centered_item(purchase['supplier']))

                self.feed_table.setItem(
                    row, 2,
                    self.make_numeric_item(f"{purchase['quantity']:.2f}", purchase['quantity'])
                )

                self.feed_table.setItem(
                    row, 3,
                    self.make_numeric_item(f"₹{purchase['price_per_unit']:.2f}", purchase['price_per_unit'])
                )

                self.feed_table.setItem(
                    row, 4,
                    self.make_numeric_item(f"₹{purchase['total_amount']:.2f}", purchase['total_amount'])
                )
                
                delete_btn = QPushButton("Delete")
                delete_btn.setProperty("danger", True)
                delete_btn.clicked.connect(
                    lambda _, pid=purchase["id"]: self.delete_feed_purchase(pid)
                )
                self.feed_table.setCellWidget(row, 5, delete_btn)
                


            self.feed_table.setSortingEnabled(True)
            self.feed_table.sortItems(0, Qt.AscendingOrder)
            self.update_subtotal()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load feed purchases: {str(e)}")
            
    def delete_feed_purchase(self, purchase_id):
        reply = QMessageBox.warning(
            self,
            "Delete Feed Purchase",
            "Are you sure you want to delete this feed purchase and its expense?\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.manager.delete_feed_purchase(purchase_id)
                QMessageBox.information(self, "Success", "Feed purchase and its expense deleted successfully.")
                self.refresh_feed_purchases()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete feed purchase: {str(e)}")    
            