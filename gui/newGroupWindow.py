from PyQt5.QtWidgets import QDialog, QGroupBox, QFormLayout, \
    QDialogButtonBox, QVBoxLayout, QMessageBox, \
    QFormLayout, QLineEdit, QLabel
from PyQt5.QtCore import pyqtSignal
from telegram_manager import TelegramManager 

class NewGroupWindow(QDialog):
    group_added = pyqtSignal() 

    def __init__(self, account, telegram_manager: TelegramManager):
        super(NewGroupWindow, self).__init__()
        self.account = account
        self.setWindowTitle(f"Добавление группы для {account['name']}")

        self.formGroupBox = QGroupBox("Заполните данные")
        form_layout = QFormLayout()
        self.link_edit = QLineEdit()
        form_layout.addRow(QLabel("Ссылка: "), self.link_edit)

        self.formGroupBox.setLayout(form_layout)

        self.ok_cancel_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.ok_cancel_box.accepted.connect(self.on_ok)
        self.ok_cancel_box.rejected.connect(self.reject)

        vbox_layout = QVBoxLayout()
        vbox_layout.addWidget(self.formGroupBox)
        vbox_layout.addWidget(self.ok_cancel_box)

        self.setLayout(vbox_layout)
        
        self.telegram_manager = telegram_manager

    def on_ok(self):
        link = self.link_edit.text().strip()
        if not link:
            self._show_error("Введите ссылку на группу.")
            return

        self.ok_cancel_box.setDisabled(True)
        
        worker = self.telegram_manager.run_async_task(
            "join_chat", 
            self.telegram_manager.join_to_chat, 
            self.account['api_id'], 
            self.account['api_hash'], 
            link
        )
        worker.signals.result.connect(self.join_success)
        worker.signals.error.connect(self.join_error)


    def join_success(self, chat_title):
        QMessageBox.information(self, "Успех", f"Успешно присоединились к чату: {chat_title}")
        self.group_added.emit() 
        self.accept()


    def join_error(self, error_tuple):
        self.ok_cancel_box.setDisabled(False)
        exctype, value, traceback_str = error_tuple
        self._show_error(f"Произошла ошибка при входе в чат: {value}")


    def _show_error(self, message):
        message_box = QMessageBox()
        message_box.setText(message)
        message_box.setWindowTitle("Ошибка!")
        message_box.setIcon(QMessageBox.Critical)
        message_box.setStandardButtons(QMessageBox.Ok)
        message_box.exec_()
