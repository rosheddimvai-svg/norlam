from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

# === Bot Config ===
TOKEN = "7845699149:AAEEKpzHFt5gd6LbApfXSsE8de64f8IaGx0"
PENDING_CHANNEL = -1003036699455
APPROVED_CHANNEL = -1002944346537
BROADCAST_CHANNEL = -1003018121134

# User list for broadcast
user_list = set()

# === Start Menu ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_list.add(user.id)

    keyboard = [
        [InlineKeyboardButton("Card Sell", callback_data="card_sell")],
        [InlineKeyboardButton("Wallet Setup / Rules", callback_data="wallet_rules")],
        [InlineKeyboardButton("Contact Admin", url="https://t.me/YourAdminUsername")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Welcome! Choose an option:", reply_markup=reply_markup
    )

# === Menu Handler ===
async def handle_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "card_sell":
        await query.message.reply_text("Please send your card details.")
    elif query.data == "wallet_rules":
        await query.message.reply_text(
            "Wallet Setup / Rules:\n"
            "- Provide correct wallet address.\n"
            "- Wrong info will be rejected.\n"
            "- All information is kept private."
        )

# === Card Submission ===
async def forward_card(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_list.add(user.id)

    text = (
        f"New Card Submission:\n"
        f"Name: {user.first_name}\n"
        f"Username: @{user.username}\n"
        f"User ID: {user.id}\n\n"
        f"Card: {update.message.text}"
    )

    keyboard = [
        [InlineKeyboardButton("Confirm", callback_data=f"confirm_{user.id}")],
        [InlineKeyboardButton("Reject", callback_data=f"reject_{user.id}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await context.bot.send_message(PENDING_CHANNEL, text, reply_markup=reply_markup)

# === Confirm / Reject ===
async def card_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    action, user_id = query.data.split("_")
    user_id = int(user_id)

    if action == "confirm":
        await context.bot.send_message(APPROVED_CHANNEL, f"Card approved for user {user_id}.")
        await context.bot.send_message(user_id, "Your card has been approved.")
    elif action == "reject":
        await context.bot.send_message(user_id, "Sorry, your card has been rejected.")

    await query.answer()

# === Broadcast Command ===
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != BROADCAST_CHANNEL:
        await update.message.reply_text("This command can only be used in the broadcast channel.")
        return

    if not context.args:
        await update.message.reply_text("Usage: /broadcast your_message")
        return

    message = " ".join(context.args)
    sent_count = 0

    for uid in list(user_list):
        try:
            await context.bot.send_message(uid, f"Broadcast:\n{message}")
            sent_count += 1
        except:
            pass

    await update.message.reply_text(f"Broadcast sent to {sent_count} users.")

# === Main ===
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_menu, pattern="^(card_sell|wallet_rules)$"))
    app.add_handler(CallbackQueryHandler(card_action, pattern="^(confirm|reject)_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_card))
    app.add_handler(CommandHandler("broadcast", broadcast))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
