import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes, ChatJoinRequestHandler
import logging

# Токен бота
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = -1003637836062  # ID канала

# Список рекламных каналов для подписки - ИСПРАВЛЕНО!
ADS_CHANNELS = [
    # Замените на реальные username каналов
    # {"name": "Канал 1", "username": "@channel1"},
    # {"name": "Канал 2", "username": "@channel2"},
]

# Временное хранилище для проверки пользователей
pending_users = {}

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    await update.message.reply_text(
        "👋 Привет! Я бот для проверки перед добавлением в *КАНАЛ*.\n"
        "Если вы уже подали заявку, я свяжусь с вами здесь.",
        parse_mode="Markdown"
    )


async def handle_chat_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик заявок на вступление в канал"""
    join_request = update.chat_join_request
    user = join_request.from_user
    chat = join_request.chat

    logger.info(
        f"Получена заявка от пользователя {user.full_name} (ID: {user.id}) в канал {chat.title}")

    # Сохраняем информацию о пользователе
    pending_users[user.id] = {
        "chat_id": chat.id,
        "username": user.username,
        "full_name": user.full_name,
        "step": "verification"
    }

    # Создаем клавиатуру для подтверждения
    keyboard = [
        [InlineKeyboardButton("✅ VERIFY ME", callback_data="verify_human")],
        [InlineKeyboardButton("❌ Cancle", callback_data="cancel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        # Отправляем сообщение пользователю в ЛС
        await context.bot.send_message(
            chat_id=user.id,
            text="👋 Для вступления в *КАНАЛ*, пожалуйста, подтвердите, что вы не бот:",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
        logger.info(f"Сообщение отправлено пользователю {user.id}")
    except Exception as e:
        logger.error(
            f"Не удалось отправить сообщение пользователю {user.id}: {e}")
        # Если не удалось отправить сообщение в ЛС, отклоняем заявку
        try:
            await join_request.decline()
        except:
            pass
        if user.id in pending_users:
            del pending_users[user.id]


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in pending_users:
        await query.edit_message_text("❌ Заявка устарела или не найдена.")
        return

    if query.data == "verify_human":
        # Проверка подписки на рекламные каналы
        pending_users[user_id]["step"] = "check_subscription"

        # Создаем клавиатуру для проверки подписки
        keyboard = []
        for channel in ADS_CHANNELS:
            # Извлекаем username без @ для ссылки
            username = channel["username"].replace('@', '')
            keyboard.append([InlineKeyboardButton(
                f"📢 Подписаться на {channel['name']}",
                url=f"https://t.me/{username}"
            )])

        keyboard.append([InlineKeyboardButton(
            "✅ Проверить подписку", callback_data="check_subs")])
        keyboard.append([InlineKeyboardButton(
            "❌ Отмена", callback_data="cancel")])

        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "📢 Для завершения проверки, пожалуйста, подпишитесь на рекламные каналы:\n\n"
            "После подписки нажмите кнопку *'Проверить подписку'*",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    elif query.data == "check_subs":
        # Проверяем подписку на все каналы
        all_subscribed = True
        not_subscribed = []

        for channel in ADS_CHANNELS:
            try:
                member = await context.bot.get_chat_member(
                    # Здесь можно использовать с @
                    chat_id=channel["username"],
                    user_id=user_id
                )
                if member.status in ['left', 'kicked']:
                    all_subscribed = False
                    not_subscribed.append(channel["name"])
            except Exception as e:
                logger.error(
                    f"Ошибка проверки подписки на {channel['username']}: {e}")
                all_subscribed = False
                not_subscribed.append(channel["name"])

        if all_subscribed:
            # Принимаем заявку
            try:
                await context.bot.approve_chat_join_request(
                    chat_id=pending_users[user_id]["chat_id"],
                    user_id=user_id
                )

                await query.edit_message_text(
                    "✅ *Проверка пройдена!* Добро пожаловать в канал!",
                    parse_mode="Markdown"
                )

                logger.info(f"Пользователь {user_id} добавлен в канал")
                del pending_users[user_id]

            except Exception as e:
                logger.error(f"Ошибка при принятии заявки: {e}")
                await query.edit_message_text(
                    "❌ Произошла ошибка при добавлении в канал. Попробуйте позже."
                )
        else:
            # Пользователь не подписан на все каналы
            keyboard = []
            for channel in ADS_CHANNELS:
                username = channel["username"].replace('@', '')
                keyboard.append([InlineKeyboardButton(
                    f"📢 Подписаться на {channel['name']}",
                    url=f"https://t.me/{username}"
                )])

            keyboard.append([InlineKeyboardButton(
                "🔄 Проверить снова", callback_data="check_subs")])
            keyboard.append([InlineKeyboardButton(
                "❌ Отмена", callback_data="cancel")])

            reply_markup = InlineKeyboardMarkup(keyboard)

            await query.edit_message_text(
                f"❌ Вы не подписаны на следующие *{len(not_subscribed)} каналов*:\n"
                f"{', '.join(not_subscribed)}\n\n"
                f"Пожалуйста, подпишитесь на все каналы и нажмите *'Проверить снова'*",
                reply_markup=reply_markup,
                parse_mode="Markdown"
            )

    elif query.data == "cancel":
        # Отклоняем заявку
        try:
            await context.bot.decline_chat_join_request(
                chat_id=pending_users[user_id]["chat_id"],
                user_id=user_id
            )
            await query.edit_message_text("❌ *Заявка отклонена*.",
                                          parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Ошибка при отклонении заявки: {e}")
            await query.edit_message_text("❌ Заявка удалена.")

        if user_id in pending_users:
            del pending_users[user_id]


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик обычных сообщений"""
    user_id = update.message.from_user.id

    if user_id in pending_users:
        if pending_users[user_id]["step"] == "verification":
            await update.message.reply_text(
                "Пожалуйста, используйте *кнопки* для подтверждения.",
                parse_mode="Markdown"
            )
    else:
        await update.message.reply_text(
            "Отправьте заявку на вступление в канал, и я свяжусь с вами.",
            parse_mode="Markdown"
        )


def main():
    """Основная функция запуска бота"""
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()

    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, handle_message))

    # Обработчик заявок на вступление
    application.add_handler(ChatJoinRequestHandler(handle_chat_join_request))

    # Запускаем бота
    print("Bot is running. Waiting for requests...")
    print(f"Channel ID: {CHANNEL_ID}")
    print("Make sure that the bot is the channel administrator!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
