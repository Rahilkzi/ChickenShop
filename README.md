# Chicken Shop Management Desktop Application

A comprehensive desktop application for managing a chicken shop business, built with Python and PyQt5.

## Features

### 📊 Dashboard & Analytics
- **Live Sales Tracking**: Real-time overview of today's performance.
- **Interactive Charts**:
  - Weekly Sales Bar Chart
  - Expense Breakdown Pie Chart (New!)
  - Top Performing Products
- **Summary Cards**: Key metrics at a glance (Profit, Credit Due, etc.).

### 🎨 Modern UI/UX
- **Theme Support**: Switch between **Light** and **Dark** modes in Settings.
- **Responsive Design**: Professional and clean interface with consistent styling.

### 💰 Sales & Finance
- **Point of Sale**: Quick billing with PDF Invoice Generation.
- **Credit Management**: Track customer dues and process credit payments.
- **Expense Tracking**:
  - Feed Purchases
  - Mortality Losses
  - Miscellaneous Expenses
- **Reports**: Generate detailed Daily & Monthly financial reports (Sales, Expenses, Profit).

### 👥 Management
- **Customer Database**: Manage Regular/Fixed customers.
- **Employee Management**: Track staff details and salaries.
- **Inventory Control**: Product Master with editable prices and categories.

## Installation

1. **Extract** the project files to your desired location.
2. **Install Dependencies**:
   ensure you have Python installed, then run:
   ```bash
   pip install -r requirements.txt
   ```
3. **Database Setup**:
   - Ensure you have MySQL Server installed and running.
   - Update `database.py` or `.env` with your database credentials.
   - The application will automatically create the necessary tables on first run.

## Usage

1. Run the application:
   ```bash
   python main.py
   ```
2. **Default Login**: (If applicable, or remove this line if no login)
3. Navigate through the tabs to manage Sales, Expenses, and view Reports.
4. Go to **Settings** to customize the App Theme and Font Sizes.

## Technologies Used

- **Language**: Python 3.x
- **GUI Framework**: PyQt5
- **Database**: MySQL (via mysql-connector-python)
- **Charting**: Matplotlib
- **PDF Generation**: FPDF