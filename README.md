# 📲 YclientsAPIClient

Telegram-бот для автоматической отправки уведомлений клиентам о записях в сервисе YClients .
Бот получает события через вебхуки, сохраняет данные в локальную БД и отправляет напоминания за 2 часа до визита.

### ПРОЕКТ В СТАДИИ РАЗРАБОТКИ!!!

### 🚀 Возможности:

✅ Приём вебхуков от YClients:

✅ Сохранение записей и клиентов в SQLite (поддержка PostgreSQL)

✅ Привязка Telegram-аккаунта клиента по номеру телефона

✅ Автоматическая отправка напоминаний за 2 часа до процедуры

✅ Полная асинхронная архитектура на FastAPI + aiogram + SQLAlchemy

✅ Поддержка часовых поясов (локальное время компании)


### 🛠 Технологии
* Python 3.11+
* FastAPI — приём вебхуков
* aiogram 3 — Telegram-бот
* SQLAlchemy 2.0+ — асинхронная ORM
* APScheduler — планировщик напоминаний
* httpx + ujson — быстрые HTTP-запросы к YClients API
* Cloudflare Tunnel — публичный HTTPS без сервера
* uv — современный менеджер зависимостей и виртуальных окружений от Astral

### 📦 Установка с uv
1. Клонируйте репозиторий
```bash
git clone https://github.com/your-username/yclients-telegram-bot.git
cd yclients-telegram-bot
```
2. Установите зависимости
```bash
uv sync
```
💡 _Команда автоматически создаст виртуальное окружение (.venv) и установит все зависимости из pyproject.toml._ 

### ⚙️ Настройка
Создайте файл .env на основе шаблона:
```text
# YClients API
YCLIENTS_PARTNER_TOKEN=ваш_партнёрский_токен
YCLIENTS_COMPANY_ID=123456789
YCLIENTS_FORM_ID=987654321
TIMEZONE=Europe/Moscow

# Telegram Bot
TELEGRAM_BOT_TOKEN=токен_от_BotFather

# FastAPI
FASTAPI_TITLE=YClients Telegram Bot
FASTAPI_DESCRIPTION=Бот для уведомлений о записях в YClients
FASTAPI_DOCS_URL=/docs
FASTAPI_OPENAPI_URL=/openapi.json

# База данных (по умолчанию — SQLite)
DATABASE_URL=sqlite+aiosqlite:///./yclients_bot.db
# Для PostgreSQL:
# DATABASE_URL=postgresql+asyncpg://user:password@localhost/yclients_bot
```
💡 Получите YCLIENTS_PARTNER_TOKEN и настройте вебхук в [Личном кабинете разработчика YClients .](https://support.yclients.com/67-68-202) 

### ▶️ Запуск
В режиме разработки
```bash
# Терминал 1: запуск FastAPI
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# Терминал 2: запуск Cloudflare Tunnel
./cloudflared tunnel --url http://localhost:8000
```
Скопируйте URL вида https://xxx.trycloudflare.com и укажите его в настройках вебхука YClients.

### 🔧 Разработка

```bash
# Линтинг
uv run ruff check src/

# Форматирование
uv run ruff format src/

# Типизация
uv run mypy src/
```