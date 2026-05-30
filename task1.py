import sys
import xml.etree.ElementTree as ET
import requests

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QLabel, QLineEdit, QComboBox, QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt


def get_exchange_rate(target_code):
    url = "https://www.cbr.ru/scripts/XML_daily.asp"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return None

        root = ET.fromstring(response.content.decode("windows-1251"))

        for valute in root.findall("Valute"):
            if valute.find("CharCode").text == target_code.upper():
                nominal = float(valute.find("Nominal").text.replace(",", "."))
                value = float(valute.find("Value").text.replace(",", "."))
                return value / nominal

        return None
    except:
        return None


def convert_rub(amount, target_currency):
    rate = get_exchange_rate(target_currency)
    if rate is None:
        return None
    return round(amount / rate, 2)


class ConverterWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("💱 Конвертер валют")
        self.setFixedWidth(400)

        main_layout = QVBoxLayout()

        title = QLabel("Конвертация RUB")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        main_layout.addWidget(title)

        input_frame = QFrame()
        input_layout = QVBoxLayout()

        self.input_amount = QLineEdit()
        self.input_amount.setPlaceholderText("Введите сумму в рублях")

        self.combo_currency = QComboBox()
        self.combo_currency.addItems(["USD", "EUR", "CNY", "KZT", "BYN", "JPY"])

        input_layout.addWidget(QLabel("Сумма"))
        input_layout.addWidget(self.input_amount)
        input_layout.addWidget(QLabel("Валюта"))
        input_layout.addWidget(self.combo_currency)

        input_frame.setLayout(input_layout)
        input_frame.setStyleSheet("padding: 10px; border: 1px solid #ddd; border-radius: 8px;")

        main_layout.addWidget(input_frame)

        self.btn_convert = QPushButton("Конвертировать")
        self.btn_convert.clicked.connect(self.handle_convert)

        self.btn_convert.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                border-radius: 10px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)

        main_layout.addWidget(self.btn_convert)

        self.label_result = QLabel("Результат: --")
        self.label_result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_result.setStyleSheet("font-size: 16px; margin-top: 10px;")

        main_layout.addWidget(self.label_result)

        self.setLayout(main_layout)

    def handle_convert(self):
        try:
            amount = float(self.input_amount.text().replace(",", "."))
        except:
            QMessageBox.warning(self, "Ошибка", "Введите норм число 😅")
            return

        target = self.combo_currency.currentText()

        result = convert_rub(amount, target)

        if result:
            self.label_result.setText(f"{result} {target}")
        else:
            QMessageBox.critical(self, "Ошибка", "Курс не получен")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = ConverterWindow()
    win.show()
    sys.exit(app.exec())