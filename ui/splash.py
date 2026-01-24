from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setFixedSize(450, 210)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Chicken Shop Management System")
        title.setFont(QFont("Arial", 15, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)

        self.status = QLabel("Starting database…")
        self.status.setFont(QFont("Arial", 14))
        self.status.setAlignment(Qt.AlignCenter)

        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(self.status)

    def set_status(self, text):
        self.status.setText(text)
