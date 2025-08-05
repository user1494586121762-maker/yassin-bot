import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters, ConversationHandler
)

TOKEN = "8454623621:AAG9uH56HApg7fmPmg1hgTWAlVT1iYOtAbw"
ADMIN_CHAT_ID = 7875021808  # معرفك كأدمن
PHONE_NUMBER = "0774631045"
OWNER_NAME = "Yassin"

# الخطوات
SELECT_PLATFORM, ENTER_ID, SELECT_AMOUNT, WAIT_PROOF = range(4)

# القوائم
platforms = ["1XBET", "Melbet", "BetWinner", "1Win"]
amounts = [50, 100, 200, 500, 1000, 5000, 10000]

# تفعيل اللوغ
logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(p, callback_data=f"platform:{p}")] for p in platforms]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("✅ اختر المنصة:", reply_markup=reply_markup)
    return SELECT_PLATFORM

async def select_platform(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    platform = query.data.split(":")[1]
    context.user_data["platform"] = platform
    await query.edit_message_text(f"✅ المنصة المختارة: {platform}\n\nأدخل الآن ID الخاص بك:")
    return ENTER_ID

async def enter_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.text
    context.user_data["user_id"] = user_id

    keyboard = [[InlineKeyboardButton(f"{amt} درهم", callback_data=f"amount:{amt}")] for amt in amounts]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("💰 اختر المبلغ للشحن:", reply_markup=reply_markup)
    return SELECT_AMOUNT

async def select_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    amount = query.data.split(":")[1]
    context.user_data["amount"] = amount

    await query.edit_message_text(
        f"✅ المبلغ المختار: {amount} درهم\n"
        f"📱 رقم الدفع: {PHONE_NUMBER}\n"
        f"👤 الإسم: {OWNER_NAME}\n\n"
        "💳 أرسل الدفع ثم أرسل صورة الإثبات هنا."
    )
    return WAIT_PROOF

async def receive_proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    platform = context.user_data.get("platform")
    amount = context.user_data.get("amount")
    user_id = context.user_data.get("user_id")

    photo = update.message.photo[-1]
    file = await photo.get_file()
    file_url = file.file_path

    await context.bot.send_message(
        chat_id=ADMIN_CHAT_ID,
        text=f"✅ طلب شحن جديد:\n\n"
             f"👤 المستخدم: {user.first_name}\n"
             f"📦 المنصة: {platform}\n"
             f"🆔 ID: {user_id}\n"
             f"💰 المبلغ: {amount} درهم\n"
             f"📸 الإثبات: {file_url}"
    )

    await update.message.reply_text("✅ تم استلام الإثبات، سيتم التحقق من الدفع.")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ تم إلغاء العملية.")
    return ConversationHandler.END

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            SELECT_PLATFORM: [CallbackQueryHandler(select_platform, pattern="^platform:")],
            ENTER_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, enter_id)],
            SELECT_AMOUNT: [CallbackQueryHandler(select_amount, pattern="^amount:")],
            WAIT_PROOF: [MessageHandler(filters.PHOTO, receive_proof)]
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(conv_handler)
    app.run_polling()

if __name__ == "__main__":
    main()