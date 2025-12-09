import asyncio
import os
from telethon import TelegramClient
from telethon.tl.functions.messages import ImportChatInviteRequest
from telethon.tl.functions.channels import JoinChannelRequest
from PyQt5.QtCore import QThread, pyqtSignal, QObject
from database import DatabaseManager

class WorkerSignals(QObject):
    finished = pyqtSignal()
    error = pyqtSignal(tuple)
    result = pyqtSignal(object)


class TelegramWorker(QThread):
    def __init__(self, target_async_func, *args, **kwargs):
        super().__init__()
        self.target_async_func = target_async_func
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()
        self.loop = asyncio.new_event_loop()

    def run(self):
        asyncio.set_event_loop(self.loop)
        try:
            result = self.loop.run_until_complete(
                self.target_async_func(*self.args, **self.kwargs)
            )
            self.signals.result.emit(result)
        except Exception as e:
            import traceback
            self.signals.error.emit((type(e), e, traceback.format_exc()))
        finally:
            self.loop.close()
            self.signals.finished.emit()


class TelegramManager:
    """Класс-обертка для Telethon API."""
    
    def __init__(self, database_manager: DatabaseManager):
        self.threads = {}
        self.db_manager = database_manager

    def _get_client(self, api_id, api_hash):
        session_name = os.path.join("sessions", str(api_id))
        return TelegramClient(session_name, api_id, api_hash)

    async def send_tg_code(self, api_id, api_hash, phone_number):
        client = self._get_client(api_id, api_hash)
        await client.connect()
        try:
            result = await client.send_code_request(phone_number)
            return result.phone_code_hash
        finally:
            if not await client.is_user_authorized():
                 await client.disconnect()


    async def sign_in(self, api_id, api_hash, phone_number, phone_hash, phone_code):
        client = self._get_client(api_id, api_hash)
        await client.connect()
        
        try:
            await client.sign_in(phone_number, phone_code, phone_code_hash=phone_hash)
            
            if await client.is_user_authorized():
                about_user = await client.get_me()
                
                self.db_manager.register_account(
                    str(about_user.id), 
                    client.api_id, 
                    client.api_hash, 
                    phone_number, 
                    about_user.first_name or '', 
                    about_user.last_name or ''
                )
                
                await client.send_message("me", "Вход в аккаунт произошёл успешно.")
                return str(about_user.id) 
            else:
                raise Exception("Не удалось авторизоваться, проверьте код или данные.")
        finally:
            await client.disconnect()

    async def join_to_chat(self, api_id, api_hash, link):
        client = self._get_client(api_id, api_hash)
        async with client:
            if "joinchat" not in link: 
                group_username = link.split("/")[-1]
                updates = await client(JoinChannelRequest(group_username))
                group_type = "public"

            else: 
                group_private_id = link.split("/")[-1]
                updates = await client(ImportChatInviteRequest(group_private_id))
                group_type = "private"
        
            chat_title = updates.chats[0].title
            
            about_user = await client.get_me()
            user_id = str(about_user.id)
            
            db_manager.add_group(user_id, group_type, link, chat_title)
            return chat_title


    def run_async_task(self, task_name, target_async_func, *args, **kwargs):
        if task_name in self.threads and not self.threads[task_name].isFinished():
            pass
            
        worker = TelegramWorker(target_async_func, *args, **kwargs)
        self.threads[task_name] = worker
        worker.start()
        return worker

