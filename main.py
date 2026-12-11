import logging
from telegram import Update
from telegram.constants import ChatType
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)
from config import settings
from database import Database
from ai_engine import AIEngine

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
)
# httpx URL lariga bot tokeni kiradi, shuning uchun loglardan yashiramiz
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

log = logging.getLogger("xazzatchat")

db = Database(settings.database_path)
ai = AIEngine(settings.ai_base_url, settings.ai_api_key, settings.ai_model)

def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Salom! Men Xazzatchat AI botiman. Guruhda meni @username bilan "
        "eslating yoki xabarimga javob bering. /help — buyruqlar."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Buyruqlar:\n"
        "/help — yordam\n"
        "/privacy — xotira va ma'lumotlar haqida\n"
        "/forget — siz haqingizdagi saqlangan xotirani o'chirish\n"
        "/status — bot holati (admin)\n\n"
        "Guruhda botga @username orqali murojaat qiling yoki uning "
        "xabariga Reply qiling. Bot AI ekanini yashirmaydi."
    )

async def privacy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Maxfiylik: bot murojaat qilingan xabar va cheklangan suhbat "
        "kontekstini javob yaratish uchun qayta ishlaydi. Xabarlar lokal "
        "SQLite bazasida saqlanishi mumkin. /forget buyrug'i sizning "
        "foydalanuvchi ID'ingizga bog'langan xotirani o'chiradi. "
        "Guruh a'zolariga bot ishlashi va ma'lumot qayta ishlanishi haqida "
        "oldindan xabar bering. Maxfiy yoki juda shaxsiy ma'lumot yubormang."
    )

async def forget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat
    if not user or not chat:
        return
    db.forget_user(chat.id, user.id)
    await update.effective_message.reply_text(
        "Sizning ushbu guruhdagi saqlangan xotirangiz o'chirildi."
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_admin(user.id):
        await update.effective_message.reply_text("Bu buyruq faqat admin uchun.")
        return
    await update.effective_message.reply_text(
        f"Bot ishlayapti. AI sozlangan: {'ha' if ai.enabled else 'yo‘q'}. "
        f"Ma'lumotlar bazasi: SQLite."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    chat = update.effective_chat
    user = update.effective_user
    if not msg or not msg.text or not chat or not user or user.is_bot:
        return
    if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return

    bot_username = context.bot.username or ""
    text = msg.text.strip()
    mentioned = bool(bot_username) and f"@{bot_username.lower()}" in text.lower()
    replied = bool(
        msg.reply_to_message
        and msg.reply_to_message.from_user
        and msg.reply_to_message.from_user.id == context.bot.id
    )
    if not mentioned and not replied:
        return

    clean = text
    if bot_username:
        import re
        clean = re.sub(
            rf"@{re.escape(bot_username)}", "", clean, flags=re.IGNORECASE
        ).strip()
    if not clean and msg.reply_to_message:
        clean = msg.reply_to_message.text or ""
    if not clean:
        await msg.reply_text("Savolingizni yozing.")
        return

    # Faqat botga aniq murojaat qilingan suhbat bo'lagi saqlanadi.
    db.save_message(chat.id, user.id, user.full_name, "user", clean)
    history = db.get_context(chat.id, limit=settings.context_limit)
    answer = await ai.reply(clean, history)
    db.save_message(chat.id, context.bot.id, "Xazzatchat AI", "assistant", answer)
    await msg.reply_text(answer)

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    log.exception("Telegram handler xatosi", exc_info=context.error)

def main():
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN topilmadi. Hosting Variables bo'limiga kiriting.")
    db.initialize()
    app = Application.builder().token(settings.bot_token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("privacy", privacy))
    app.add_handler(CommandHandler("forget", forget))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(error_handler)
    log.info("Xazzatchat AI ishga tushmoqda")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
