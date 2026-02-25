import json
import os
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, 
                             QSpinBox, QDialogButtonBox, QLabel, QMessageBox, QApplication, QComboBox)
from PyQt5.QtCore import Qt
from ui.styles import apply_styles

SETTINGS_FILE = "settings.json"

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.resize(300, 250)
        self.initUI()
        self.load_settings()

    def initUI(self):
        layout = QVBoxLayout()

        self.form_layout = QFormLayout()

        # Theme Selector
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        self.form_layout.addRow("Application Theme:", self.theme_combo)

        # Font Sizes
        self.main_font_size = QSpinBox()
        self.main_font_size.setRange(10, 30)
        self.main_font_size.setValue(14)
        self.form_layout.addRow("Main Font Size (px):", self.main_font_size)

        self.header_font_size = QSpinBox()
        self.header_font_size.setRange(10, 30)
        self.header_font_size.setValue(16)
        self.form_layout.addRow("Header Font Size (px):", self.header_font_size)

        self.title_font_size = QSpinBox()
        self.title_font_size.setRange(10, 30)
        self.title_font_size.setValue(20)
        self.form_layout.addRow("Title Font Size (px):", self.title_font_size)

        layout.addLayout(self.form_layout)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.save_settings)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

        self.setLayout(layout)

    def load_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    settings = json.load(f)
                    self.main_font_size.setValue(settings.get("font_size_main", 14))
                    self.header_font_size.setValue(settings.get("font_size_header", 16))
                    self.title_font_size.setValue(settings.get("font_size_title", 20))
                    
                    # Set Theme
                    current_theme = settings.get("theme", "Dark")
                    index = self.theme_combo.findText(current_theme)
                    if index >= 0:
                        self.theme_combo.setCurrentIndex(index)
            except Exception:
                pass  # Use defaults if error

    def save_settings(self):
        settings = {
            "font_size_main": self.main_font_size.value(),
            "font_size_header": self.header_font_size.value(),
            "font_size_title": self.title_font_size.value(),
            "theme": self.theme_combo.currentText()
        }
        
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(settings, f, indent=4)
            
            # Re-apply styles immediately
            apply_styles(QApplication.instance())
            QMessageBox.information(self, "Success", "Settings saved successfully!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save settings: {str(e)}")
