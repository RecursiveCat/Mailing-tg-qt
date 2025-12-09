import sqlite3
import os

class DatabaseManager:
    """Класс для управления базой данных SQLite."""
    
    CREATE_TABLES_SQL = """
    CREATE TABLE IF NOT EXISTS accounts (
        user_id TEXT PRIMARY KEY,
        api_id INTEGER,
        api_hash TEXT,
        phone TEXT,
        name TEXT,
        message_limit INTEGER,
        can_mail BOOLEAN
    );
    CREATE TABLE IF NOT EXISTS groups (
        user_id TEXT,
        group_type TEXT,
        link TEXT PRIMARY KEY,
        name TEXT,
        message_text TEXT,
        mail_range INTEGER,
        type_mailing TEXT,
        FOREIGN KEY (user_id) REFERENCES accounts(user_id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS plan_mail (
        user_id TEXT,
        plan_time TEXT,
        chat_name TEXT,
        PRIMARY KEY (user_id, plan_time, chat_name),
        FOREIGN KEY (user_id) REFERENCES accounts(user_id) ON DELETE CASCADE
    );
    """
    
    def __init__(self, db_path='database.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path) 
        self._initialize_db()

    def _initialize_db(self):
        cursor = self.conn.cursor()
        cursor.executescript(self.CREATE_TABLES_SQL)
        self.conn.commit()
        cursor.close()

    def _execute(self, query, params=None, fetch_one=False, fetch_all=False):
        cursor = self.conn.cursor()
        if params is None:
            params = []
        
        cursor.execute(query, params)
        self.conn.commit()
        
        if fetch_one:
            result = cursor.fetchone()
        elif fetch_all:
            result = cursor.fetchall()
        else:
            result = None
            
        cursor.close()
        return result
    
    def register_account(self, user_id, api_id, api_hash, phone, first_name, last_name, limit=50, can_mail=False):
        query = "INSERT INTO accounts VALUES (?, ?, ?, ?, ?, ?, ?)"
        name = f"{first_name} {last_name}".strip()
        params = (user_id, api_id, api_hash, phone, name, limit, can_mail)
        self._execute(query, params)

    def delete_account(self, user_id):
        self._execute("DELETE FROM accounts WHERE user_id = ?", (user_id,))

    def get_all_accounts(self, can_mailing=None):
        query = "SELECT user_id, api_id, api_hash, phone, name, message_limit, can_mail FROM accounts"
        params = []
        if can_mailing is not None:
            query += " WHERE can_mail = ?"
            params.append(int(can_mailing))
            
        accounts_data = self._execute(query, params, fetch_all=True)
        
        accounts = []
        for row in accounts_data:
            accounts.append({
                "user_id"      : row[0],
                "api_id"       : row[1],
                "api_hash"     : row[2],
                "phone"        : row[3],
                "name"         : row[4],
                "message_limit": int(row[5]),
                "can_mail"     : bool(row[6])
            })
        return accounts

    def set_account_settings(self, user_id, message_limit, can_mail):
        query = "UPDATE accounts SET message_limit = ?, can_mail = ? WHERE user_id = ?"
        params = (int(message_limit), int(can_mail), user_id)
        self._execute(query, params)


    def add_group(self, user_id, group_type, link, title, message_text='Не указано', mail_range=10, type_mailing='ranger'):
        query = "INSERT OR IGNORE INTO groups VALUES (?, ?, ?, ?, ?, ?, ?)"
        params = (user_id, group_type, link, title, message_text, mail_range, type_mailing)
        self._execute(query, params)

    def delete_group(self, link):
        self._execute("DELETE FROM groups WHERE link = ?", (link,))

    def get_groups(self, user_id, type_mailing=None):
        query = "SELECT user_id, group_type, link, name, message_text, mail_range, type_mailing FROM groups WHERE user_id = ?"
        params = [user_id]
        
        if type_mailing in ["ranger", "planner"]:
            query += " AND type_mailing = ?"
            params.append(type_mailing)
            
        groups_data = self._execute(query, params, fetch_all=True)
        
        groups = []
        for row in groups_data:
            groups.append({
                "user_id"      : row[0],
                "group_type"   : row[1],
                "link"         : row[2],
                "name"         : row[3],
                "message_text" : row[4],
                "mail_range"   : int(row[5]),
                "type_mailing" : row[6]
            })
        return groups

    def get_group_by_link(self, link):
        query = "SELECT user_id, group_type, link, name, message_text, mail_range, type_mailing FROM groups WHERE link = ?"
        row = self._execute(query, (link,), fetch_one=True)
        if row:
            return {
                "user_id"      : row[0],
                "group_type"   : row[1],
                "link"         : row[2],
                "name"         : row[3],
                "message_text" : row[4],
                "mail_range"   : int(row[5]),
                "type_mailing" : row[6]
            }
        return None

    def set_group_settings(self, user_id, type_mailing, mail_range, message_text, link):
        query = "UPDATE groups SET type_mailing = ?, mail_range = ?, message_text = ? WHERE user_id = ? AND link = ?"
        params = (type_mailing, int(mail_range), message_text, user_id, link)
        self._execute(query, params)

    def new_plan(self, user_id, mail_time, chat_name):
        query = "INSERT INTO plan_mail VALUES (?, ?, ?)"
        params = (user_id, mail_time, chat_name)
        self._execute(query, params)

    def delete_plan(self, user_id, chat_name, plan_time):
        query = "DELETE FROM plan_mail WHERE user_id = ? AND chat_name = ? AND plan_time = ?"
        params = (user_id, chat_name, plan_time)
        self._execute(query, params)
        
    def get_plans(self, user_id, chat_name=None):
        query = "SELECT user_id, plan_time, chat_name FROM plan_mail WHERE user_id = ?"
        params = [user_id]
        
        if chat_name:
            query += " AND chat_name = ?"
            params.append(chat_name)
            
        plans_data = self._execute(query, params, fetch_all=True)
        
        plans = []
        for row in plans_data:
            plans.append({
                "user_id"  : row[0],
                "plan_time": row[1],
                "chat_name": row[2]
            })
        return plans

db_manager = DatabaseManager()
