from PyQt5.QtWidgets import (QTableWidgetItem, QLineEdit, QDoubleSpinBox,
                              QSpinBox, QComboBox, QDateEdit, QTextEdit,
                              QAbstractSpinBox)
from PyQt5.QtCore import Qt, QTimer


def centered_item(text):
    item = QTableWidgetItem(str(text))
    item.setTextAlignment(Qt.AlignCenter)
    return item


def aligned_item(text, alignment=Qt.AlignCenter):
    item = QTableWidgetItem(str(text))
    item.setTextAlignment(alignment)
    return item


class _DateSortItem(QTableWidgetItem):
    """QTableWidgetItem that displays dd-MM-yyyy but sorts by ISO date."""
    def __init__(self, sort_key, display_text):
        super().__init__(display_text)
        self._sort_key = sort_key
        self.setTextAlignment(Qt.AlignCenter)

    def __lt__(self, other):
        if isinstance(other, _DateSortItem):
            return self._sort_key < other._sort_key
        return super().__lt__(other)


def date_item(date_obj):
    """Create a centered date item that displays dd-MM-yyyy but sorts chronologically."""
    from datetime import date, datetime
    if isinstance(date_obj, datetime):
        sort_key = date_obj.strftime('%Y-%m-%d %H:%M:%S')
        display = date_obj.strftime('%d-%m-%Y')
    elif isinstance(date_obj, date):
        sort_key = date_obj.strftime('%Y-%m-%d')
        display = date_obj.strftime('%d-%m-%Y')
    else:
        sort_key = str(date_obj)
        display = str(date_obj)
    return _DateSortItem(sort_key, display)


def setup_auto_select(fields):
    """Select all text on focus for QLineEdit, QDoubleSpinBox, QSpinBox, editable QComboBox."""
    for field in fields:
        if isinstance(field, (QDoubleSpinBox, QSpinBox)):
            le = field.lineEdit()
            le.installEventFilter(_create_focus_filter(le))
        elif isinstance(field, QComboBox) and field.isEditable():
            le = field.lineEdit()
            le.installEventFilter(_create_combo_focus_filter(field))
        elif isinstance(field, QLineEdit):
            field.installEventFilter(_create_focus_filter(field))


def _create_focus_filter(widget):
    """Create a QObject event filter that selects all text on focus-in."""
    from PyQt5.QtCore import QObject, QEvent

    class FocusSelectFilter(QObject):
        def eventFilter(self, obj, event):
            if event.type() == QEvent.FocusIn:
                QTimer.singleShot(0, obj.selectAll)
            return False

    return FocusSelectFilter(widget)


def _create_combo_focus_filter(combo):
    """Create a filter that clears editable QComboBox text on focus so user can type to search."""
    from PyQt5.QtCore import QObject, QEvent

    class ComboClearFilter(QObject):
        def __init__(self, combo_widget):
            super().__init__(combo_widget)
            self._combo = combo_widget

        def eventFilter(self, obj, event):
            if event.type() == QEvent.FocusIn:
                QTimer.singleShot(0, lambda: obj.clear())
            return False

    return ComboClearFilter(combo)


def setup_form_navigation(fields, submit_btn=None):
    """Press Enter to move focus to next field; last field triggers submit."""
    for i, field in enumerate(fields):
        if i < len(fields) - 1:
            next_field = fields[i + 1]
            _connect_enter(field, lambda nf=next_field: _focus_widget(nf))
        elif submit_btn is not None:
            _connect_enter(field, submit_btn.click)


def _focus_widget(widget):
    """Set focus on a widget, handling special types."""
    if isinstance(widget, (QDoubleSpinBox, QSpinBox)):
        widget.setFocus()
        QTimer.singleShot(0, widget.selectAll)
    elif isinstance(widget, QComboBox) and widget.isEditable():
        widget.setFocus()
        QTimer.singleShot(0, lambda: widget.lineEdit().clear())
    elif isinstance(widget, QComboBox):
        widget.setFocus()
        widget.showPopup()
    elif isinstance(widget, QTextEdit):
        widget.setFocus()
    else:
        widget.setFocus()


def _connect_enter(widget, callback):
    """Connect the Enter/Return key press to a callback for various widget types."""
    if isinstance(widget, QLineEdit):
        widget.returnPressed.connect(callback)
    elif isinstance(widget, (QDoubleSpinBox, QSpinBox)):
        widget.lineEdit().returnPressed.connect(callback)
    elif isinstance(widget, QComboBox):
        if widget.isEditable():
            widget.lineEdit().returnPressed.connect(callback)
        else:
            widget.installEventFilter(_EnterKeyFilter(widget, callback))
    elif isinstance(widget, QDateEdit):
        widget.lineEdit().returnPressed.connect(callback)
    elif isinstance(widget, QTextEdit):
        # QTextEdit uses Enter for newlines, skip Enter navigation
        pass


class _EnterKeyFilter:
    """Event filter that triggers callback on Enter key for non-editable combos."""
    def __new__(cls, widget, callback):
        from PyQt5.QtCore import QObject, QEvent, Qt as QtCore_Qt

        class Filter(QObject):
            def __init__(self, parent, cb):
                super().__init__(parent)
                self._cb = cb

            def eventFilter(self, obj, event):
                if (event.type() == QEvent.KeyPress and
                        event.key() in (QtCore_Qt.Key_Return, QtCore_Qt.Key_Enter)):
                    self._cb()
                    return True
                return False

        return Filter(widget, callback)
