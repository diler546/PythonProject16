import sys
import json
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QListWidget, QTextEdit, QPushButton,
                             QInputDialog, QMessageBox)

class NotesApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.notes = {}
        self.current_note = None
        self.data_file = "notes_data.json"
        self.load_notes()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Мои заметки")
        self.setGeometry(100, 100, 800, 500)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.note_list = QListWidget()
        self.note_list.itemClicked.connect(self.on_note_selected)
        left_layout.addWidget(self.note_list)

        btn_add = QPushButton("Новая заметка")
        btn_add.clicked.connect(self.add_note)
        btn_del = QPushButton("Удалить заметку")
        btn_del.clicked.connect(self.delete_note)
        left_layout.addWidget(btn_add)
        left_layout.addWidget(btn_del)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        self.text_edit = QTextEdit()
        self.text_edit.textChanged.connect(self.save_current_note)
        right_layout.addWidget(self.text_edit)

        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 2)

        self.update_note_list()
        self.setStyleSheet("""
            QMainWindow { background-color: #2b2b2b; }
            QListWidget { background-color: #3c3f41; color: white; font-size: 12pt; }
            QTextEdit { background-color: #ffffff; font-size: 11pt; }
            QPushButton { background-color: #5a5a5a; color: white; padding: 6px; border-radius: 4px; }
            QPushButton:hover { background-color: #6e6e6e; }
        """)

    def load_notes(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.notes = json.load(f)
            except:
                self.notes = {}

    def save_notes_to_file(self):
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=2)

    def update_note_list(self):
        self.note_list.clear()
        for title in self.notes.keys():
            self.note_list.addItem(title)

    def add_note(self):
        title, ok = QInputDialog.getText(self, "Новая заметка", "Введите название:")
        if ok and title.strip():
            if title in self.notes:
                QMessageBox.warning(self, "Ошибка", "Заметка с таким именем уже существует")
                return
            self.notes[title] = ""
            self.update_note_list()
            self.save_notes_to_file()

    def delete_note(self):
        current = self.note_list.currentItem()
        if current:
            title = current.text()

            reply = QMessageBox.question(self, "Удаление", f"Удалить заметку '{title}'?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                del self.notes[title]
                self.update_note_list()
                self.text_edit.clear()
                self.current_note = None
                self.save_notes_to_file()

    def on_note_selected(self, item):
        title = item.text()
        self.current_note = title
        self.text_edit.blockSignals(True)
        self.text_edit.setText(self.notes.get(title, ""))
        self.text_edit.blockSignals(False)

    def save_current_note(self):
        if self.current_note is not None:
            self.notes[self.current_note] = self.text_edit.toPlainText()
            self.save_notes_to_file()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NotesApp()
    window.show()
    sys.exit(app.exec())