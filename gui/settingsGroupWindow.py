from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTimeEdit, QTextEdit, \
    QFormLayout, QRadioButton, QGroupBox, QDialogButtonBox, \
    QMessageBox, QLabel, QSpinBox, QListWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import pyqtSignal, QTime, QDateTime
from database import DatabaseManager

class SettingsGroupWindow(QDialog):
    data_changed = pyqtSignal()
    
    def __init__(self, selected_group, database_manager: DatabaseManager):
        super(SettingsGroupWindow, self).__init__()
        self.group = selected_group
        self.setWindowTitle(f"Настройки группы: {selected_group['name']}")

        
        self.layout = QVBoxLayout(self)

        self.formGroupBox = QGroupBox("Настройки")
        form_layout = QFormLayout()

        self.planner_radio_button = QRadioButton("Планнер (По времени)")
        self.planner_radio_button.type_mailing = "planner"
        if self.group['type_mailing'] == "planner": self.planner_radio_button.setChecked(True)
        form_layout.addWidget(self.planner_radio_button)
        
        self.ranger_radio_button = QRadioButton("Интервал (Каждые N минут)")
        self.ranger_radio_button.type_mailing = "ranger"
        if self.group['type_mailing'] == "ranger": self.ranger_radio_button.setChecked(True)
        form_layout.addWidget(self.ranger_radio_button)

        self.message_text = QTextEdit()
        self.message_text.setPlainText(self.group['message_text'])
        form_layout.addRow(QLabel("Сообщение:"), self.message_text)

        self.mail_range = QSpinBox()
        self.mail_range.setRange(1, 60 * 24) 
        self.mail_range.setValue(int(self.group['mail_range']))
        form_layout.addRow(QLabel("Интервал (мин.):"), self.mail_range)

        planner_layout = QHBoxLayout()
        
        self.plan_list = QListWidget()
        self.load_plans()
        
        planner_layout.addWidget(self.plan_list)

        buttons_layout = QVBoxLayout(self)
        for button_text, slot in (
                ("Добавить план",  self.new_plan),
                ("Удалить план",   self.delete_plan)):

            button = QPushButton(button_text)
            buttons_layout.addWidget(button)
            button.clicked.connect(slot)
        buttons_layout.addStretch(1) 
            
        planner_layout.addLayout(buttons_layout)

        ok_cancel_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        ok_cancel_box.accepted.connect(self.on_ok)
        ok_cancel_box.rejected.connect(self.reject)

        self.formGroupBox.setLayout(form_layout)
        self.layout.addWidget(self.formGroupBox)
        self.layout.addLayout(planner_layout)
        self.layout.addWidget(ok_cancel_box)

        self.setLayout(self.layout)
        
        self.db_manager = database_manager

    def load_plans(self):
        self.plan_list.clear()
        self.list_plans_from_database = self.db_manager.get_plans(self.group['user_id'], self.group['name'])
        self.list_plans_from_database_only_names = [plan['plan_time'] 
                                                    for plan in self.list_plans_from_database]
        self.plan_list.addItems(self.list_plans_from_database_only_names)
        if self.plan_list.count() > 0:
            self.plan_list.setCurrentRow(0)


    def on_ok(self):
        type_mailing = "planner" if self.planner_radio_button.isChecked() else "ranger"
        
        self.db_manager.set_group_settings(
            self.group['user_id'],
            type_mailing,
            self.mail_range.value(),
            self.message_text.toPlainText(),
            self.group['link'])
            
        self.data_changed.emit() 
        self.accept()


    def new_plan(self):
        new_plan_window = NewPlanWindow(self.group, self.db_manager)
        new_plan_window.plan_added.connect(self.handle_plan_added)
        new_plan_window.exec_()
        

    def handle_plan_added(self):
        self.load_plans() 
        self.data_changed.emit() 


    def delete_plan(self):
        plans_list_row = self.plan_list.currentRow()
        plans_item = self.plan_list.item(plans_list_row)
        if plans_item is not None:
            plan_time_str = plans_item.text()
            plan = next((p for p in self.list_plans_from_database if p['plan_time'] == plan_time_str), None)
            
            if plan:
                plan_time = plan["plan_time"]
                reply = QMessageBox.question(self, "Предупреждение",
                    "Вы действительно хотите удалить этот план?", 
                    QMessageBox.Yes | QMessageBox.No)
                
                if reply == QMessageBox.Yes:
                    self.db_manager.delete_plan(self.group['user_id'], self.group['name'], plan_time)
                    self.plan_list.takeItem(plans_list_row)
                    self.handle_plan_added() 



class NewPlanWindow(QDialog):
    plan_added = pyqtSignal()

    def __init__(self, group, database_manager: DatabaseManager):
        super(NewPlanWindow, self).__init__()
        self.group = group
        self.setWindowTitle(f"Новый план для {group['name']}")

        self.layout = QVBoxLayout(self)

        self.layout.addWidget(
            QLabel("Введите время (ЧЧ:ММ), на которое вы хотите запланировать отправку: ")
            )
        
        self.planner_time_edit = QTimeEdit(self)
        self.planner_time_edit.setDisplayFormat("hh:mm")
        
        self.planner_time_edit.setTime(QTime.currentTime()) 
        self.layout.addWidget(self.planner_time_edit)

        ok_cancel_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        ok_cancel_box.accepted.connect(self.on_ok)
        ok_cancel_box.rejected.connect(self.reject)

        self.layout.addWidget(ok_cancel_box)
        self.setLayout(self.layout)
        
        self.db_manager = database_manager
    
    def on_ok(self):
        plan_time_str = self.planner_time_edit.dateTime().toString('hh:mm')
        
        existing_plans = self.db_manager.get_plans(self.group['user_id'], self.group['name'])
        if plan_time_str in [p['plan_time'] for p in existing_plans]:
             QMessageBox.critical(self, "Ошибка", f"План на время {plan_time_str} уже существует.")
             return
             
        self.db_manager.new_plan(
            self.group['user_id'], 
            plan_time_str, 
            self.group['name'])
            
        self.plan_added.emit() 
        self.accept()
