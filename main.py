from config import token
from telegram import Update
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
    ConversationHandler,
    CallbackQueryHandler,
)
from telegram.constants import ParseMode

telegram_token = token

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎁 Gift a book", callback_data="gift_book")],
        [InlineKeyboardButton("🔍 Search for a book", callback_data="ask_book")],
    ])
    await update.message.reply_text(
        f"Hello, {user.first_name}! What would you like to do?",
        reply_markup=keyboard)



async def gift_book(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    context.user_data.clear()
    context.user_data["action"] = "gift"
    await update.callback_query.edit_message_text(
        "<b>Selected:</b> Gift a book\n\n📖 <b>Book title:</b>\n(e.g.: War and Peace)",
        parse_mode=ParseMode.HTML, reply_markup=None)
    return BOOKNAME

async def search_book(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    context.user_data.clear()
    context.user_data["action"] = "search"
    # await update.callback_query.message.reply_text(f"**Book title**: \n(e.g.: War and Peace)", )
    await update.callback_query.edit_message_text(
        "<b>Selected:</b> Search for a book\n\n<b>📖 Book title:</b>\n(e.g.: War and Peace)",
        parse_mode=ParseMode.HTML, reply_markup=None)
    return BOOKNAME

# -----------------------------------------------------------------------------------------------ASKERS

async def ask_author(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✍️ <b>Author</b>:\n(e.g.: Leo Tolstoy)",
        parse_mode=ParseMode.HTML)

async def ask_year(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📅 <b>Year published</b>:\n(e.g.: 2019)",
        parse_mode=ParseMode.HTML)

async def ask_quality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⭐ <b>Condition (1-10)</b>:",
        parse_mode=ParseMode.HTML)

async def ask_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🖼️ <b>Send a photo of the book</b>",
        parse_mode=ParseMode.HTML)

async def ask_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📝 <b>Comment</b>:",
        parse_mode=ParseMode.HTML)



# --- savers
async def save_bookname(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(update)
    context.user_data['bookname']=update.message.text
    match context.user_data["action"]:
        case "gift":
            await ask_author(update, context)
        case "search":
            await ask_author(update, context)
    return AUTHOR

async def save_author(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data['author']=update.message.text
    print(update)
    match context.user_data["action"]:
        case "gift":
            await ask_quality(update, context)
            return QUALITY
        case "search":
            await ask_year(update, context)
            return YEAR

async def save_year(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(update)
    context.user_data['year']=update.message.text
    match context.user_data["action"]:
        case "gift":
            pass # gift won't ask for year
        case "search":
            await ask_quality(update, context)
    return QUALITY

async def save_quality(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(update)
    context.user_data['quality']=update.message.text
    match context.user_data["action"]:
        case "gift":
            await ask_photo(update, context)
            return PHOTO
        case "search":
            await ask_comment(update, context)
            return COMMENT

async def save_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(update)
    context.user_data['photo_id']=update.message.photo[-1].file_id
    match context.user_data["action"]:
        case "gift":
            await ask_comment(update, context)
            return COMMENT
        case "search":
            pass # search won't ask for photo

async def save_comment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(update)
    context.user_data['comment']=update.message.text
    match context.user_data["action"]:
        case "gift":
            await update.message.reply_text(f"Thank you for your answers.\nYour listing will be ready shortly.",)
        case "search":
            await update.message.reply_text(f"Thank you for your answers.\nYour listing will be ready shortly.", )

    context.user_data.clear()
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text("Cancelled. Use /start to begin again.")
    return ConversationHandler.END

#-----------------------------------------------------------------------   MAIN   ----------------------------------------------------------------------------------

BOOKNAME, AUTHOR, YEAR, QUALITY, PHOTO, COMMENT = range(6)
conv_handler = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(gift_book, pattern="^gift_book$"),
        CallbackQueryHandler(search_book, pattern="^ask_book$"),
        ],
    states={
        BOOKNAME: [CommandHandler("cancel", cancel), MessageHandler(filters.TEXT, save_bookname)],
        AUTHOR: [CommandHandler("cancel", cancel), MessageHandler(filters.TEXT, save_author)],
        YEAR: [CommandHandler("cancel", cancel), MessageHandler(filters.TEXT, save_year)],
        QUALITY: [CommandHandler("cancel", cancel), MessageHandler(filters.TEXT, save_quality)],
        PHOTO: [CommandHandler("cancel", cancel), MessageHandler(filters.PHOTO, save_photo)],
        COMMENT: [CommandHandler("cancel", cancel), MessageHandler(filters.TEXT, save_comment)],
    },
    fallbacks=[], 
)
# the reason i used "/cancel" in each state separately, because if i put it only in [fallbacks], the fallback will never get activated. 
# instead, the conv_handler will save "/cancel" as the author's name, because it still is a text, and states accept texts

def main() -> None:

    application = Application.builder().token(telegram_token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(conv_handler)

    application.run_polling()



if __name__ == "__main__":
    main()
