import asyncio
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ===== НАСТРОЙКИ =====
warns = {}
TOKEN = "8512950190:AAHPYYModEL6vt6BuROiiy2P7si1yIQQLB8"
BOT_USERNAME = "alb_manager_bot"  # без @
CHANNEL = "@alb_manager"  # пока не используется жёстко

bot = Bot(token=TOKEN)
dp = Dispatcher()

# ===== КНОПКИ =====
start_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔔 Подписаться", url=f"https://t.me/{CHANNEL[1:]}")],
    [InlineKeyboardButton(text="✅ Проверить подписку", callback_data="check")]
])

main_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📖 Help", callback_data="help")],
    [InlineKeyboardButton(
        text="➕ Добавить в группу",
        url=f"https://t.me/{BOT_USERNAME}?startgroup=true"
    )]
])

# ===== /start =====
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        "👋 Привет!\n\n"
        "Я чат-менеджер.\n"
        "Подпишись на канал и нажми кнопку ниже.",
        reply_markup=start_kb
    )

# ===== Проверка подписки (ВРЕМЕННО ПУСКАЕМ ВСЕХ) =====
@dp.callback_query(lambda c: c.data == "check")
async def check_sub(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "✅ Добро пожаловать!\n\n"
        "Теперь ты можешь пользоваться ботом.",
    )
    await callback.message.answer(
        "Главное меню:",
        reply_markup=main_kb
    )

# ===== HELP =====
@dp.callback_query(lambda c: c.data == "help")
async def help_btn(callback: types.CallbackQuery):
    await callback.message.answer(
        "📖 Список команд:\n\n"
        "/ban — забанить пользователя\n"
        "/help — помощь\n\n"
        "ℹ️ Команды работают в группе, где бот админ."
    )

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    await message.answer(
        "📖 Список команд:\n\n"
        "/ban — забанить пользователя\n"
        "/help — помощь"
    )

# ===== /ban =====
@dp.message(Command("ban"))
async def ban_cmd(message: types.Message):
    if message.chat.type not in ["group", "supergroup"]:
        await message.answer("❌ Команда работает только в группе.")
        return

    # бот админ?
    bot_member = await bot.get_chat_member(message.chat.id, bot.id)
    if bot_member.status not in ["administrator", "creator"]:
        await message.answer("❌ Я должен быть админом.")
        return

    if not message.reply_to_message:
        await message.answer("❗ Используй команду ответом на сообщение.")
        return

    user = message.reply_to_message.from_user

    # нельзя банить админов
    target_member = await bot.get_chat_member(message.chat.id, user.id)
    if target_member.status in ["administrator", "creator"]:
        await message.answer("❌ Нельзя забанить администратора.")
        return

    args = message.text.split()
    days = 1
    if len(args) > 1:
        days = int(args[1])

    until_date = datetime.now() + timedelta(days=days)

    try:
        await bot.ban_chat_member(
            chat_id=message.chat.id,
            user_id=user.id,
            until_date=until_date
        )

        await message.answer(
            f"🔨 Пользователь @{user.username or user.first_name} "
            f"забанен на {days} дней."
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка при бане:\n{e}")

@dp.message(Command("unban"))
async def unban_cmd(message: types.Message):
    # только группы
    if message.chat.type not in ["group", "supergroup"]:
        await message.answer("❌ Команда работает только в группе.")
        return

    # бот админ?
    bot_member = await bot.get_chat_member(message.chat.id, bot.id)
    if bot_member.status not in ["administrator", "creator"]:
        await message.answer("❌ Я должен быть админом.")
        return

    if not message.reply_to_message:
        await message.answer("❗ Используй /unban ответом на сообщение.")
        return

    user = message.reply_to_message.from_user

    try:
        await bot.unban_chat_member(
            chat_id=message.chat.id,
            user_id=user.id,
            only_if_banned=True
        )

        await message.answer(
            f"✅ Пользователь @{user.username or user.first_name} разбанен."
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка при разбане:\n{e}")

@dp.message(Command("mute"))
async def mute_cmd(message: types.Message):
    if message.chat.type not in ["group", "supergroup"]:
        await message.answer("❌ Команда работает только в группе.")
        return

    # бот админ?
    bot_member = await bot.get_chat_member(message.chat.id, bot.id)
    if bot_member.status not in ["administrator", "creator"]:
        await message.answer("❌ Я должен быть админом.")
        return

    if not message.reply_to_message:
        await message.answer("❗ Используй /mute ответом на сообщение.")
        return

    user = message.reply_to_message.from_user

    # нельзя мутить админов
    target_member = await bot.get_chat_member(message.chat.id, user.id)
    if target_member.status in ["administrator", "creator"]:
        await message.answer("❌ Нельзя замутить администратора.")
        return

    args = message.text.split()
    minutes = 5  # по умолчанию

    if len(args) > 1:
        minutes = int(args[1])

    until_date = datetime.now() + timedelta(minutes=minutes)

    try:
        await bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=user.id,
            permissions=types.ChatPermissions(can_send_messages=False),
            until_date=until_date
        )

        await message.answer(
            f"🔇 Пользователь @{user.username or user.first_name} "
            f"замучен на {minutes} минут."
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка при муте:\n{e}")

@dp.message(Command("unmute"))
async def unmute_cmd(message: types.Message):
    if message.chat.type not in ["group", "supergroup"]:
        await message.answer("❌ Команда работает только в группе.")
        return

    # бот админ?
    bot_member = await bot.get_chat_member(message.chat.id, bot.id)
    if bot_member.status not in ["administrator", "creator"]:
        await message.answer("❌ Я должен быть админом.")
        return

    if not message.reply_to_message:
        await message.answer("❗ Используй /unmute ответом на сообщение.")
        return

    user = message.reply_to_message.from_user

    try:
        await bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=user.id,
            permissions=types.ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_polls=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
            )
        )

        await message.answer(
            f"🔊 Пользователь @{user.username or user.first_name} "
            f"размучен."
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка при снятии мута:\n{e}")

@dp.message(Command("warn"))
async def warn_cmd(message: types.Message):
    if message.chat.type not in ["group", "supergroup"]:
        await message.answer("❌ Команда работает только в группе.")
        return

    # бот админ?
    bot_member = await bot.get_chat_member(message.chat.id, bot.id)
    if bot_member.status not in ["administrator", "creator"]:
        await message.answer("❌ Я должен быть админом.")
        return

    if not message.reply_to_message:
        await message.answer("❗ Используй /warn ответом на сообщение.")
        return

    user = message.reply_to_message.from_user

    # нельзя варнить админов
    target_member = await bot.get_chat_member(message.chat.id, user.id)
    if target_member.status in ["administrator", "creator"]:
        await message.answer("❌ Нельзя выдать предупреждение администратору.")
        return

    user_id = user.id
    warns[user_id] = warns.get(user_id, 0) + 1

    if warns[user_id] >= 3:
        try:
            await bot.ban_chat_member(
                chat_id=message.chat.id,
                user_id=user_id
            )
            warns[user_id] = 0  # сброс после бана

            await message.answer(
                f"🔨 Пользователь @{user.username or user.first_name} "
                f"забанен за 3 предупреждения."
            )
        except Exception as e:
            await message.answer(f"❌ Ошибка при бане:\n{e}")
    else:
        await message.answer(
            f"⚠️ Пользователь @{user.username or user.first_name} "
            f"получил предупреждение ({warns[user_id]}/3)."
        )

@dp.message(Command("unwarn"))
async def unwarn_cmd(message: types.Message):
    if message.chat.type not in ["group", "supergroup"]:
        await message.answer("❌ Команда работает только в группе.")
        return

    # бот админ?
    bot_member = await bot.get_chat_member(message.chat.id, bot.id)
    if bot_member.status not in ["administrator", "creator"]:
        await message.answer("❌ Я должен быть админом.")
        return

    if not message.reply_to_message:
        await message.answer("❗ Используй /unwarn ответом на сообщение.")
        return

    user = message.reply_to_message.from_user

    # нельзя с админов
    target_member = await bot.get_chat_member(message.chat.id, user.id)
    if target_member.status in ["administrator", "creator"]:
        await message.answer("❌ Нельзя снимать предупреждение у администратора.")
        return

    user_id = user.id

    if user_id in warns and warns[user_id] > 0:
        warns[user_id] -= 1
        await message.answer(
            f"✅ Предупреждение снято у @{user.username or user.first_name}. "
            f"Текущее количество: {warns[user_id]}/3"
        )
    else:
        await message.answer(
            f"⚠️ У @{user.username or user.first_name} нет предупреждений."
        )

# ===== ЗАПУСК =====
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
