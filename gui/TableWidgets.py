from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout,\
                                        QTextEdit, QPushButton, QMessageBox
from PyQt5 import QtCore
import asyncio

from .accountsWindow import AccountsWindow
from database import DatabaseManager
from telegram_manager import TelegramManager
import os

class TableWidgets(QWidget):
    def __init__(self, parent = None, db_manager: DatabaseManager, tg_manager: TelegramManager):
        super(QWidget, self).__init__(parent)

        main_layout = QVBoxLayout(self)
        
        buttons_layout = QHBoxLayout()
        self.button_start = QPushButton("Начать рассылку")
        self.button_settings = QPushButton("Настройки")

        self.button_start.clicked.connect(self.start_mailing)
        self.button_settings.clicked.connect(self.open_accounts_window)

        buttons_layout.addWidget(self.button_start)
        buttons_layout.addWidget(self.button_settings)
        
        main_layout.addLayout(buttons_layout)
        self.setLayout(main_layout)
        
        self.db_manager = db_manager
        self.tg_manager = tg_manager

    def start_mailing(self):
        message_box = QMessageBox()
        message_box.setText("Запустите второй exe файл в папке.")
        message_box.setWindowTitle("Ошибка!")
        message_box.setIcon(QMessageBox.Information)
        message_box.setStandardButtons(QMessageBox.Ok)
        message_box.exec_()

    def open_accounts_window(self):
        accounts_window = AccountsWindow(self.db_manager, self.tg_manager)
        accounts_window.exec_()



