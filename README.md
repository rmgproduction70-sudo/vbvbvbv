# Telegram Channel Join Request Bot

A Telegram bot that handles channel join requests with human verification and subscription checks.

## Features
- 🤖 Automatic handling of channel join requests
- ✅ Human verification button
- 📢 Multiple channel subscription check
- 🔄 Real-time subscription verification
- 🚀 Easy to configure

## Requirements
- Python 3.7+
- python-telegram-bot v20.0+

## Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/telegram-channel-join-bot.git
cd telegram-channel-join-bot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

## Quick Start

1. **Create a bot** via [@BotFather](https://t.me/botfather) and get the token
2. **Add bot to your channel** as administrator with permission to approve join requests
3. **Configure** `BOT_TOKEN` and `CHANNEL_ID` in the code
4. **Add channels** to check subscription in `ADS_CHANNELS` list
5. **Run the bot**:
```bash
python bot.py
```

## Configuration
```python
BOT_TOKEN = "YOUR_BOT_TOKEN"
CHANNEL_ID = -1001234567890  # Your channel ID

ADS_CHANNELS = [
    {"name": "Channel 1", "username": "@channel1"},
    {"name": "Channel 2", "username": "@channel2"},
]
```

---

# Telegram бот для заявок в канал

Бот для обработки заявок на вступление в Telegram канал с проверкой на ботов и подписками на рекламные каналы.

## Возможности
- 🤖 Автоматическая обработка заявок на вступление
- ✅ Кнопка подтверждения "Я не бот"
- 📢 Проверка подписки на несколько каналов
- 🔄 Мгновенная проверка подписки
- 🚀 Простая настройка

## Требования
- Python 3.7+
- python-telegram-bot v20.0+

## Установка

1. **Клонируйте репозиторий**
```bash
git clone https://github.com/yourusername/telegram-channel-join-bot.git
cd telegram-channel-join-bot
```

2. **Установите зависимости**
```bash
pip install -r requirements.txt
```

## Быстрый старт

1. **Создайте бота** через [@BotFather](https://t.me/botfather) и получите токен
2. **Добавьте бота в канал** как администратора с правом принимать заявки
3. **Настройте** `BOT_TOKEN` и `CHANNEL_ID` в коде
4. **Добавьте каналы** для проверки подписки в список `ADS_CHANNELS`
5. **Запустите бота**:
```bash
python bot.py
```

## Настройка
```python
BOT_TOKEN = "ТОКЕН_БОТА"
CHANNEL_ID = -1001234567890  # ID вашего канала

ADS_CHANNELS = [
    {"name": "Канал 1", "username": "@channel1"},
    {"name": "Канал 2", "username": "@channel2"},
]
```
