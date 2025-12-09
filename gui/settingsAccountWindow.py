from PyQt5.QtWidgets import QDialog, QGroupBox, QFormLayout, QMessageBox, \
    QListWidget, QLabel, QPushButton, QDialogButtonBox, QVBoxLayout, QHBoxLayout, \
    QWidget, QSpinBox, QTextEdit, QCheckBox, QTabWidget
from PyQt5.QtCore import pyqtSignal
from .settingsGroupWindow import SettingsGroupWindow
from .newGroupWindow import NewGroupWindow
from database import DatabaseManager
from telegram_manager import TelegramManager

class SettingsAccountWindow(QDialog):
    data_changed = pyqtSignal()
    
    def __init__(self, account, database_manager: DatabaseManager, telegram_manager: TelegramManager):
        super(SettingsAccountWindow, self).__init__()
        self.account = account
        self.setWindowTitle(f"Настройки аккаунта: {account['name']}")
        
        self.layout = QVBoxLayout()

        self.tabs = QTabWidget()
        self.tab_general = QWidget()
        self.tab_groups = QWidget()

        self.tabs.addTab(self.tab_general, "Общие")
        self.tabs.addTab(self.tab_groups,  "Группы")


        self.tab_general.layout = QVBoxLayout(self)

        self.formGroupBox = QGroupBox("Настройки")
        form_layout = QFormLayout()
        
        self.can_mailing = QCheckBox("Может рассылать")
        self.can_mailing.setChecked(self.account['can_mail'])
        form_layout.addWidget(self.can_mailing)

        self.message_limit = QSpinBox()
        self.message_limit.setRange(1, 1000) 
        self.message_limit.setValue(int(self.account['message_limit']))
        form_layout.addRow(QLabel("Лимит сообщений:"), self.message_limit)

        self.formGroupBox.setLayout(form_layout)
        self.tab_general.layout.addWidget(self.formGroupBox)
        self.tab_general.setLayout(self.tab_general.layout)

        self.tab_groups.layout = QHBoxLayout(self)

        self.groups_list = QListWidget()
        self.load_groups() 

        buttons_layout = QVBoxLayout(self)
        for button_text, slot in (
                ("Добавить",  self.new_group),
                ("Удалить",   self.delete_group),
                ("Настроить", self.settings_group)):

            button = QPushButton(button_text)
            buttons_layout.addWidget(button)
            button.clicked.connect(slot)

        self.tab_groups.layout.addWidget(self.groups_list)
        self.tab_groups.layout.addLayout(buttons_layout)
        self.tab_groups.setLayout(self.tab_groups.layout)

        ok_cancel_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        ok_cancel_box.accepted.connect(self.on_ok)
        ok_cancel_box.rejected.connect(self.reject)

        self.layout.addWidget(self.tabs)
        self.layout.addWidget(ok_cancel_box)

        self.setLayout(self.layout)
        
        self.db_manager = database_manager

    def load_groups(self):
        self.groups_list.clear()
        self.list_groups_from_database = self.db_manager.get_groups(self.account['user_id'])
        self.list_groups_from_database_only_names = [group['name'] 
                                                     for group in self.list_groups_from_database]

        self.groups_list.addItems(self.list_groups_from_database_only_names)
        if self.groups_list.count() > 0:
            self.groups_list.setCurrentRow(0)


    def on_ok(self):
        self.db_manager.set_account_settings(
            self.account['user_id'], 
            self.message_limit.value(), 
            self.can_mailing.isChecked()
        )
        self.data_changed.emit() 
        self.accept()


    def new_group(self):
        new_group_window = NewGroupWindow(self.account, self.telegram_manager)
        new_group_window.group_added.connect(self.handle_group_added)
        new_group_window.exec_()
        

    def handle_group_added(self):
        self.load_groups() 
        self.data_changed.emit() 


    def delete_group(self):
        groups_list_row = self.groups_list.currentRow()
        group_item = self.groups_list.item(groups_list_row)
        if group_item is not None:
            group_name = group_item.text()
            group = next((g for g in self.list_groups_from_database if g['name'] == group_name), None)
            
            if group:
                link = group["link"]
                reply = QMessageBox.question(self, "Предупреждение",
                    "Вы действительно хотите удалить эту группу?", 
                    QMessageBox.Yes | QMessageBox.No)
                
                if reply == QMessageBox.Yes:
                    self.db_manager.delete_group(link)
                    self.groups_list.takeItem(groups_list_row)
                    # Обновление локальных списков
                    del self.list_groups_from_database[self.list_groups_from_database.index(group)]
                    del self.list_groups_from_database_only_names[self.list_groups_from_database_only_names.index(group_name)]
                    self.data_changed.emit()


    def settings_group(self):
        groups_list_row = self.groups_list.currentRow()
        group_item = self.groups_list.item(groups_list_row)
        if group_item is not None:
            group_name = group_item.text()
            group_data = next((g for g in self.list_groups_from_database if g['name'] == group_name), None)
            
            if group_data:
                group = self.db_manager.get_group_by_link(group_data["link"])
                if group:
                    settings_group_window = SettingsGroupWindow(group)
                    settings_group_window.data_changed.connect(self.handle_group_added)
                    settings_group_window.exec_()
