from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel,
                             QMessageBox, QGroupBox,
                             QGridLayout, QSplitter, QTableWidget, QHeaderView, QTableWidgetItem)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from datetime import datetime, timedelta

import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

import json
import os

class SalesChartWidget(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        self.setLayout(layout)
        
    def get_theme_colors(self):
        theme = "Dark"
        if os.path.exists("settings.json"):
            try:
                with open("settings.json", "r") as f:
                    settings = json.load(f)
                    theme = settings.get("theme", "Dark")
            except:
                pass
        
        if theme == "Dark":
            return {'text': '#e0e0e0', 'face': '#2b2b2b', 'bar': '#3a86ff'}
        else:
            return {'text': '#333333', 'face': '#f5f5f5', 'bar': '#3a86ff'}

    def update_chart(self):
        self.figure.clear()
        
        # Apply Theme
        colors = self.get_theme_colors()
        self.figure.patch.set_facecolor(colors['face'])
        
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(colors['face'])
        
        # Get data
        stats = self.manager.get_daily_sales_stats(7)
        if not stats:
            ax.text(0.5, 0.5, 'No Data Available', 
                   horizontalalignment='center', verticalalignment='center',
                   color=colors['text'])
            self.canvas.draw()
            return

        dates = [s['sale_date'].strftime('%d/%m') for s in stats]
        sales = [float(s['total_sales']) for s in stats]
        
        # Plot
        bars = ax.bar(dates, sales, color=colors['bar'])
        
        # Style
        ax.set_title('Last 7 Days Sales', fontsize=12, color=colors['text'])
        ax.set_ylabel('Sales (₹)', color=colors['text'])
        ax.tick_params(axis='x', colors=colors['text'])
        ax.tick_params(axis='y', colors=colors['text'])
        
        # Spine colors
        ax.spines['bottom'].set_color(colors['text'])
        ax.spines['top'].set_color(colors['text']) 
        ax.spines['left'].set_color(colors['text'])
        ax.spines['right'].set_color(colors['text'])
        
        ax.grid(axis='y', linestyle='--', alpha=0.3, color=colors['text'])
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    '₹{:.0f}'.format(height),
                    ha='center', va='bottom', fontsize=8, color=colors['text'])
            
        self.figure.tight_layout()
        self.canvas.draw()

class ExpensePieChartWidget(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        self.setLayout(layout)
    
    def get_theme_colors(self):
        theme = "Dark"
        if os.path.exists("settings.json"):
            try:
                with open("settings.json", "r") as f:
                    settings = json.load(f)
                    theme = settings.get("theme", "Dark")
            except:
                pass
        
        if theme == "Dark":
            return {'text': '#e0e0e0', 'face': '#2b2b2b'}
        else:
            return {'text': '#333333', 'face': '#f5f5f5'}

    def update_chart(self):
        self.figure.clear()
        
        colors = self.get_theme_colors()
        self.figure.patch.set_facecolor(colors['face'])
        
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(colors['face'])
        
        # Get data
        breakdown = self.manager.get_expense_breakdown(30)
        
        if not breakdown:
            ax.text(0.5, 0.5, 'No Expenses', 
                   horizontalalignment='center', verticalalignment='center',
                   color=colors['text'])
            self.canvas.draw()
            return
            
        labels = [item['type'] for item in breakdown if float(item['total']) > 0]
        sizes = [float(item['total']) for item in breakdown if float(item['total']) > 0]
        
        # Plot
        # For pie charts, labels are outside by default.
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                          startangle=90)
        
        ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
        ax.set_title('Expenses (Last 30 Days)', fontsize=12, color=colors['text'])
        
        # Style text
        for text in texts:
            text.set_color(colors['text']) # Label color
            text.set_fontsize(9)
            
        for autotext in autotexts:
            autotext.set_color('white') # Percentages inside slices (usually dark slices)
            autotext.set_fontsize(8)
            autotext.set_weight('bold')
            
        self.figure.tight_layout()
        self.canvas.draw()

class TopProductsWidget(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        
        title = QLabel("Top 5 Products (This Month)")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title)
        
        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Product", "Revenue"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        
    def update_data(self):
        # Get start/end of current month
        today = datetime.now()
        start_date = today.replace(day=1).strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')
        
        report = self.manager.get_product_sales_report(start_date, end_date)
        
        self.table.setRowCount(0)
        
        # Take top 5
        top_products = report[:5] if report else []
        
        for p in top_products:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(p['product_name']))
            self.table.setItem(row, 1, QTableWidgetItem("₹{:.2f}".format(p['total_revenue'])))

class DashboardTab(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.initUI()
        
    def initUI(self):
        main_layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Dashboard Summary")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        header_layout.addWidget(title)
        
        refresh_btn = QPushButton("Refresh Dashboard")
        refresh_btn.setFont(QFont("Arial", 14))
        refresh_btn.clicked.connect(self.refresh_data)
        header_layout.addWidget(refresh_btn)
        
        main_layout.addLayout(header_layout)
        
        # Create Splitter for content
        splitter = QSplitter(Qt.Vertical)
        
        # Top Section: Cards
        cards_widget = QWidget()
        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)

        self.card_labels = {}
        card_data = [
            ("Today's Sales", "today_sales", 0, 0),
            ("Today's Expenses", "today_expenses", 0, 1),
            ("Today's Profit", "today_profit", 0, 2),
            ("Total Customers", "total_customers", 1, 0),
            ("Total Employees", "total_employees", 1, 1),
            ("Total Credit Due", "total_credit_due", 1, 2),
            ("Month's Sales", "month_sales", 2, 0),
            ("Month's Expenses", "month_expenses", 2, 1),
            ("Month's Profit", "month_profit", 2, 2),
        ]

        for label, key, row, col in card_data:
            card = QGroupBox(label)
            card.setFont(QFont("Arial", 12, QFont.Bold))
            card_layout_inner = QVBoxLayout()
            value_label = QLabel("0")
            value_label.setFont(QFont("Arial", 22, QFont.Bold))
            value_label.setAlignment(Qt.AlignCenter)
            card_layout_inner.addWidget(value_label)
            card.setLayout(card_layout_inner)
            cards_layout.addWidget(card, row, col)
            self.card_labels[key] = value_label
            
        cards_widget.setLayout(cards_layout)
        splitter.addWidget(cards_widget)
        
        # Bottom Section: Charts & Lists
        bottom_widget = QWidget()
        bottom_layout = QHBoxLayout()
        
        # Sales Chart
        self.chart_widget = SalesChartWidget(self.manager)
        bottom_layout.addWidget(self.chart_widget, 2)
        
        # Expense Pie Chart
        self.expense_chart_widget = ExpensePieChartWidget(self.manager)
        bottom_layout.addWidget(self.expense_chart_widget, 2)
        
        # Top Products
        self.top_products_widget = TopProductsWidget(self.manager)
        bottom_layout.addWidget(self.top_products_widget, 1)
        
        bottom_widget.setLayout(bottom_layout)
        splitter.addWidget(bottom_widget)
        
        main_layout.addWidget(splitter)
        self.setLayout(main_layout)

        # Initial data load
        self.refresh_data()

        # Global font for tab
        # self.setFont(QFont("Arial", 15))

        # Initial data load
        self.refresh_data()
    
    def refresh_data(self):
        try:
            # Update Cards
            summary = self.manager.get_dashboard_summary()
            for key, value in summary.items():
                if key in ["today_sales", "today_expenses", "today_profit", "total_credit_due", 
                          "month_sales", "month_expenses", "month_profit"]:
                    self.card_labels[key].setText("₹{:.2f}".format(value))
                else:
                    self.card_labels[key].setText(str(value))
            
            # Update Chart
            self.chart_widget.update_chart()
            self.expense_chart_widget.update_chart()
            
            # Update Top Products
            self.top_products_widget.update_data()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load dashboard data:\n{str(e)}")
