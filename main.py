from PyQt5.QtWidgets import QMainWindow, QApplication
from gui.TableWidgets import TableWidgets 
from database import DatabaseManager
from telegram_manager import TelegramManager
import sys
import os

class App(QMainWindow):
    def __init__(self):
        super(App, self).__init__()
        self.title = "Менеджер Рассылок Telegram"
        
        os.makedirs("sessions", exist_ok=True)
        db_manager = DatabaseManager()
        tg_manager = TelegramManager(db_manager)
        
        self.setWindowTitle(self.title)
        self.table_widgets = TableWidgets(db_manager, tg_manager)
        self.setCentralWidget(self.table_widgets)
        self.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    try:
        app.setStyle("Breeze")
    except:
        app.setStyle("Fusion")
        
    mainWindow = App()
    sys.exit(app.exec_())
