# Telegram Spammer & Account Manager (PyQt)

A desktop application for managing multiple Telegram accounts and configuring mass mailing campaigns, built using **PyQt5**, **Telethon**, and **SQLite**.

### Features
- **Account Management:** Add and configure multiple accounts using API ID/Hash.
- **Mailing Configuration:** Set message text and choose between mailing types (interval or scheduled planner).
- **Database:** All account and setting data is stored locally in **SQLite**.
- **Asynchronous Operations:** Telegram operations (authorization, joining chats) run in background threads (`QThread`) to ensure the GUI remains responsive.

### Structure
- `database.py` — SQLite database management layer.
- `telegram_manager.py` — Telethon API wrapper, handling authorization and sessions using threads.
- `gui/` — All PyQt user interface files.
- `sessions/` — Directory for storing Telethon session files.

### Status and Notes

 ⚠️ **Project is not maintained.**
This application was developed in **2022**. It is provided as a showcase for using PyQt with Telethon, but it is no longer actively supported and may contain outdated methods for interacting with the Telegram API.

