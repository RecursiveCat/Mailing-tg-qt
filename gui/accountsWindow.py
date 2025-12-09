from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout,\
    QListWidget, QPushButton, QMessageBox
from PyQt5.QtCore import pyqtSignal, QCoreApplication
from .newAccountsWindow import NewAccountsWindow, 
from .settingsAccountWindow import SettingsAccountWindow
from database import DatabaseManager
from telegram_manager import TelegramManager
import os

class AccountsWindow(QDialog):
    data_changed = pyqtSignal() 

    def __init__(self, database_manager: DatabaseManager, telegram_manager: TelegramManager):
        super(AccountsWindow, self).__init__()
        self.setWindowTitle("Манипуляции над аккаунтами")

        self.accounts_list = QListWidget()
        self.load_accounts() 

        vbox_layout = QVBoxLayout()

        for button_text, slot in (
                ("Новый",      self.new_account),
                ("Настроить",  self.settings_account),
                ("Удалить",    self.delete_account),
                ("Выйти",      self.accept)):

            button = QPushButton(button_text)
            vbox_layout.addWidget(button)
            button.clicked.connect(slot)

        hbox_layout = QHBoxLayout()
        hbox_layout.addWidget(self.accounts_list)
        hbox_layout.addLayout(vbox_layout)

        self.setLayout(hbox_layout)

        self.db_manager = database_manager
        self.telegram_manager = telegram_manager

    def load_accounts(self):
        self.accounts_list.clear() 
        self.list_accounts_from_database = self.db_manager.get_all_accounts()
        self.list_accounts_from_database_only_names = [account['name'] 
                                                        for account in self.list_accounts_from_database] 

        self.accounts_list.addItems(self.list_accounts_from_database_only_names)
        if self.accounts_list.count() > 0:
            self.accounts_list.setCurrentRow(0)

    def new_account(self):
        new_accounts_window = NewAccountsWindow(self.telegram_manager)
        new_accounts_window.account_added.connect(self.handle_account_added)
        new_accounts_window.exec_()

    def handle_account_added(self):
        self.load_accounts() 
        self.data_changed.emit() 

    def settings_account(self):
        accounts_list_row = self.accounts_list.currentRow()
        account_item = self.accounts_list.item(accounts_list_row)
        if account_item is not None:
            account_name = account_item.text()
            account = next((a for a in self.list_accounts_from_database if a['name'] == account_name), None)
            
            if account:
                settings_account_window = SettingsAccountWindow(account, self.db_manager, self.telegram_manager)
                settings_account_window.data_changed.connect(self.handle_account_added) 
                settings_account_window.exec_()
                
    def delete_account(self):
        accounts_list_row = self.accounts_list.currentRow()
        account_item = self.accounts_list.item(accounts_list_row)
        if account_item is not None:
            account_name = account_item.text()
            account = next((a for a in self.list_accounts_from_database if a['name'] == account_name), None)
            
            if account:
                user_id = account["user_id"]
                api_id = account["api_id"]
                
                reply = QMessageBox.question(self, "Предупреждение",
                    "Вы действительно хотите удалить этот аккаунт?", 
                    QMessageBox.Yes | QMessageBox.No)
                
                if reply == QMessageBox.Yes:
                    self.db_manager.delete_account(user_id)
                    
                    try:
                        session_file = os.path.join("sessions", f"{api_id}.session")
                        if os.path.exists(session_file):
                            os.remove(session_file)
                    except Exception:
                        pass 
                        
                    self.accounts_list.takeItem(accounts_list_row)
                    del self.list_accounts_from_database[self.list_accounts_from_database.index(account)]
                    del self.list_accounts_from_database_only_names[self.list_accounts_from_database_only_names.index(account_name)]
                    self.data_changed.emit()
                    QMessageBox.information(self, "Успех", f"Аккаунт {account_name} удален.")
