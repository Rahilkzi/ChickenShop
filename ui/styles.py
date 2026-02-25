def apply_styles(app):
    """
    Apply a modern theme to the entire application based on settings.
    """
    import json
    import os

    # 1. Define Themes
    THEMES = {
        "Dark": {
            "BG": "#2b2b2b",
            "BG_DARKER": "#1e1e1e",
            "TEXT": "#e0e0e0",
            "TEXT_MUTED": "#a0a0a0",
            "ACCENT": "#3a86ff",
            "ACCENT_HOVER": "#4cc9f0",
            "BORDER": "#404040",
            "TABLE_HEADER": "#333333",
            "TABLE_ALT": "#323232",
            "SUCCESS": "#2a9d8f",
            "DANGER": "#e63946",
            "INPUT_BG": "#1e1e1e",
        },
        "Light": {
            "BG": "#f5f5f5",
            "BG_DARKER": "#ffffff",
            "TEXT": "#333333",
            "TEXT_MUTED": "#666666",
            "ACCENT": "#3a86ff",     # Keep blue as brand color
            "ACCENT_HOVER": "#4cc9f0",
            "BORDER": "#cccccc",
            "TABLE_HEADER": "#e0e0e0",
            "TABLE_ALT": "#f9f9f9",
            "SUCCESS": "#2a9d8f",
            "DANGER": "#e63946",
            "INPUT_BG": "#ffffff",
        }
    }

    # 2. Load Settings
    defaults = {
        "font_size_main": 14,
        "font_size_header": 16,
        "font_size_title": 20,
        "theme": "Dark"  # Default theme
    }
    
    if os.path.exists("settings.json"):
        try:
            with open("settings.json", "r") as f:
                settings = json.load(f)
                defaults.update(settings)
        except Exception:
            pass

    # 3. Select Theme Colors
    current_theme = defaults["theme"]
    if current_theme not in THEMES:
        current_theme = "Dark"
    
    colors = THEMES[current_theme]

    # 4. Prepare Font Sizes
    FONT_FAMILY = "Segoe UI, Arial, sans-serif"
    FONT_SIZE_MAIN = f"{defaults['font_size_main']}px"
    FONT_SIZE_HEADER = f"{defaults['font_size_header']}px"
    FONT_SIZE_TITLE = f"{defaults['font_size_title']}px"

    # 5. Build Stylesheet
    style_sheet = f"""
        /* Main Window & General */
        QMainWindow {{
            background-color: {colors["BG"]};
        }}
        QWidget {{
            background-color: {colors["BG"]};
            color: {colors["TEXT"]};
            font-family: "{FONT_FAMILY}";
            font-size: {FONT_SIZE_MAIN};
        }}
        
        /* Tab Widget */
        QTabWidget::pane {{
            border: 1px solid {colors["BORDER"]};
            background-color: {colors["BG"]};
        }}
        QTabBar::tab {{
            background-color: {colors["BG_DARKER"]};
            color: {colors["TEXT_MUTED"]};
            padding: 10px 20px;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
            margin-right: 2px;
        }}
        QTabBar::tab:selected {{
            background-color: {colors["ACCENT"]};
            color: white;
            font-weight: bold;
        }}
        QTabBar::tab:hover:!selected {{
            background-color: {colors["BORDER"]};
        }}

        /* Buttons */
        QPushButton {{
            background-color: {colors["ACCENT"]};
            color: white;
            border: none;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {colors["ACCENT_HOVER"]};
        }}
        QPushButton:pressed {{
            background-color: {colors["ACCENT"]};
        }}
        QPushButton:disabled {{
            background-color: {colors["BORDER"]};
            color: {colors["TEXT_MUTED"]};
        }}
        
        QPushButton[danger="true"] {{
            background-color: {colors["DANGER"]};
        }}
        QPushButton[danger="true"]:hover {{
            background-color: #ff6b6b;
        }}
        QPushButton[danger="true"]:disabled {{
            background-color: {colors["BORDER"]};
            color: {colors["TEXT_MUTED"]};
        }}

        /* Input Fields */
        QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QComboBox {{
            background-color: {colors["INPUT_BG"]};
            border: 1px solid {colors["BORDER"]};
            border-radius: 4px;
            padding: 6px;
            color: {colors["TEXT"]};
            selection-background-color: {colors["ACCENT"]};
        }}
        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
            border: 1px solid {colors["ACCENT"]};
        }}
        
        /* Combo Box */
        QComboBox::drop-down {{
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 20px;
            border-left-width: 0px;
            border-top-right-radius: 3px;
            border-bottom-right-radius: 3px;
        }}

        /* Tables */
        QTableWidget {{
            background-color: {colors["BG_DARKER"]};
            alternate-background-color: {colors["TABLE_ALT"]};
            gridline-color: {colors["BORDER"]};
            selection-background-color: {colors["ACCENT"]};
            selection-color: white;
            border: 1px solid {colors["BORDER"]};
        }}
        QHeaderView::section {{
            background-color: {colors["TABLE_HEADER"]};
            color: {colors["TEXT"]};
            padding: 8px;
            border: 1px solid {colors["BORDER"]};
            font-weight: bold;
            font-size: {FONT_SIZE_HEADER};
        }}
        QTableCornerButton::section {{
            background-color: {colors["TABLE_HEADER"]};
            border: 1px solid {colors["BORDER"]};
        }}

        /* Labels */
        QLabel {{
            color: {colors["TEXT"]};
            background-color: transparent; /* Fix for labels inside other widgets */
        }}

        /* Scrollbars */
        QScrollBar:vertical {{
            border: none;
            background: {colors["BG_DARKER"]};
            width: 10px;
            margin: 0px 0px 0px 0px;
        }}
        QScrollBar::handle:vertical {{
            background: {colors["BORDER"]};
            min-height: 20px;
            border-radius: 5px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {colors["ACCENT"]};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}

        /* Group Box */
        QGroupBox {{
            border: 1px solid {colors["BORDER"]};
            border-radius: 5px;
            margin-top: 10px;
            padding-top: 10px;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
            color: {colors["ACCENT"]};
            background-color: {colors["BG"]}; /* Ensures title is readable */
        }}
    """
    
    app.setStyleSheet(style_sheet)
