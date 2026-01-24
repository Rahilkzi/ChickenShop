from PyQt5.QtWidgets import QTableWidgetItem
from PyQt5.QtCore import Qt

def centered_item(text):
    item = QTableWidgetItem(str(text))
    item.setTextAlignment(Qt.AlignCenter)
    return item


def aligned_item(text, alignment=Qt.AlignCenter):
    item = QTableWidgetItem(str(text))
    item.setTextAlignment(alignment)
    return item

