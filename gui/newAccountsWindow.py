from PyQt5.QtWidgets import QDialog, QGroupBox, QFormLayout,\
    QLabel, QPushButton, QDialogButtonBox, QVBoxLayout, QLineEdit, QMessageBox
from telegram_manager import TelegramManager 

class NewAccountsWindow(QDialog):
    account_added = pyqtSignal()

    def __init__(self, telegram_manager: TelegramManager):
        super(NewAccountsWindow, self).__init__()

        self.formGroupBox = QGroupBox("Заполните данные")
        form_layout = QFormLayout()

        self.api_id_edit = QLineEdit()
        self.api_hash_edit = QLineEdit()
        self.phone_number_edit = QLineEdit()

        form_layout.addRow(QLabel("Api_Id: "), self.api_id_edit)
        form_layout.addRow(QLabel("Api_Hash: "), self.api_hash_edit)
        form_layout.addRow(QLabel("Номер:"), self.phone_number_edit)
        
        self.send_code_button = QPushButton("Отправить код")
        self.send_code_button.clicked.connect(self.send_tg_code)
        form_layout.addWidget(self.send_code_button)

        self.tg_code_edit = QLineEdit()
        self.tg_code_edit.setEnabled(False)
        form_layout.addRow(QLabel("Введите код:"), self.tg_code_edit)
        
        self.formGroupBox.setLayout(form_layout)

        self.ok_button = QDialogButtonBox(QDialogButtonBox.Ok)
        self.ok_button.accepted.connect(self.on_ok)
        self.ok_button.setDisabled(True) 
        
        cancel_button = QDialogButtonBox(QDialogButtonBox.Cancel)
        cancel_button.rejected.connect(self.reject)

        vbox_layout = QVBoxLayout()
        vbox_layout.addWidget(self.formGroupBox)
        vbox_layout.addWidget(self.ok_button)
        vbox_layout.addWidget(cancel_button)

        self.setLayout(vbox_layout)

        self.api_id = None
        self.api_hash = None
        self.phone_number = None
        self.phone_code_hash = None
        self.setWindowTitle("Новый аккаунт")

        self.telegram_manager = telegram_manager

    def on_ok(self):
        self.ok_button.setEnabled(False) 
        code = self.tg_code_edit.text().strip()
        if not code:
            self._show_error("Введите код авторизации.")
            self.ok_button.setEnabled(True) 
            return

        worker = self.telegram_manager.run_async_task(
            "sign_in", 
            self.telegram_manager.sign_in, 
            self.api_id, self.api_hash, self.phone_number, 
            self.phone_code_hash, code
        )
        worker.signals.result.connect(self.sign_in_success)
        worker.signals.error.connect(self.sign_in_error)


    def sign_in_success(self, user_id):
        QMessageBox.information(self, "Успех", f"Аккаунт {user_id} успешно зарегистрирован.")
        self.account_added.emit()
        self.accept()


    def sign_in_error(self, error_tuple):
        self.ok_button.setEnabled(True) 
        exctype, value, traceback_str = error_tuple
        self._show_error(f"Произошла ошибка при входе в аккаунт: {value}")


    def send_tg_code(self):
        self.api_id_edit.setReadOnly(True)
        self.api_hash_edit.setReadOnly(True)
        self.phone_number_edit.setReadOnly(True)
        self.send_code_button.setDisabled(True)

        self.api_id = self.api_id_edit.text().strip()
        self.api_hash = self.api_hash_edit.text().strip()
        self.phone_number = self.phone_number_edit.text().strip()

        try:
            if not self.api_id or not self.api_hash or not self.phone_number:
                raise ValueError("Все поля API и номера телефона должны быть заполнены.")
            
            self.api_id = int(self.api_id) 
            
        except ValueError as e:
            self._show_error(f"Некорректный ввод: {e}")
            self._enable_fields()
            return
            
        worker = self.telegram_manager.run_async_task(
            "send_code", 
            self.telegram_manager.send_tg_code, 
            self.api_id, self.api_hash, self.phone_number
        )
        worker.signals.result.connect(self.send_code_success)
        worker.signals.error.connect(self.send_code_error)


    def send_code_success(self, phone_code_hash):
        self.phone_code_hash = phone_code_hash
        self.tg_code_edit.setEnabled(True)
        self.ok_button.setEnabled(True)
        QMessageBox.information(self, "Успех", "Код авторизации отправлен. Введите его и нажмите ОК.")


    def send_code_error(self, error_tuple):
        self._enable_fields()
        exctype, value, traceback_str = error_tuple
        self._show_error(f"Произошла ошибка при отправке кода: {value}")


    def _show_error(self, message):
        error_message_box = QMessageBox()
        error_message_box.setText(message)
        error_message_box.setWindowTitle("Ошибка!")
        error_message_box.setIcon(QMessageBox.Critical)
        error_message_box.setStandardButtons(QMessageBox.Ok)
        error_message_box.exec_()
        
        
    def _enable_fields(self):
        self.api_id_edit.setReadOnly(False)
        self.api_hash_edit.setReadOnly(False)
        self.phone_number_edit.setReadOnly(False)
        self.send_code_button.setDisabled(False)
