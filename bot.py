
import os, json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "7265050173"))
APP_URL = "https://mening-birinchi-saytim-production.up.railway.app"
CATEGORIES = ["Choy-Kofe","Sut mahsulotlari","Go'sht","Meva-Sabzavot","Shirinlik","Go'zallik va Gigiyena","Uy-ro'zg'or","Hayvonlar uchun"]
USERS_FILE = "users.json"
waiting_marketing = set()

def load_users():
    try:
        return set(json.load(open(USERS_FILE)))
    except:
        return set()

def save_user(uid):
    users = load_users(); users.add(uid)
    json.dump(list(users), open(USERS_FILE,"w"))

def main_menu(uid):
    rows = [[InlineKeyboardButton("🛒 Do'konni ochish", web_app=WebAppInfo(url=APP_URL))],
            [InlineKeyboardButton("📂 Kategoriyalar", callback_data="cats")],
            [InlineKeyboardButton("🔥 Aksiyalar", callback_data="promo"),
             InlineKeyboardButton("📦 Buyurtmalarim", callback_data="orders")]]
    if uid == ADMIN_ID:
        rows.append([InlineKeyboardButton("👑 ADMIN PANEL", callback_data="admin")])
    return InlineKeyboardMarkup(rows)

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    save_user(update.effective_user.id)
    await update.message.reply_text("Assalomu alaykum! TEZ BOZOR 24/7 ga xush kelibsiz 🛒\n30 daqiqada eshigingizda!", reply_markup=main_menu(update.effective_user.id))

async def buttons(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer(); uid = q.from_user.id
    if q.data == "cats":
        rows = [[InlineKeyboardButton(c, web_app=WebAppInfo(url=APP_URL))] for c in CATEGORIES]
        rows.append([InlineKeyboardButton("⬅️ Orqaga", callback_data="back")])
        await q.edit_message_text("Kategoriyani tanlang:", reply_markup=InlineKeyboardMarkup(rows))
    elif q.data == "promo":
        await q.edit_message_text("🔥 Aksiya!\nPromo kod: TEZ10\n10% chegirma!", reply_markup=main_menu(uid))
    elif q.data == "orders":
        await q.edit_message_text("📦 Hozircha buyurtmangiz yo'q.", reply_markup=main_menu(uid))
    elif q.data == "back":
        await q.edit_message_text("Asosiy menyu:", reply_markup=main_menu(uid))
    elif q.data == "admin" and uid == ADMIN_ID:
        rows = [[InlineKeyboardButton("📊 Statistika", callback_data="stats")],
                [InlineKeyboardButton("📣 Marketing xabar", callback_data="marketing")],
                [InlineKeyboardButton("🧾 Cheklar", callback_data="cheklar")],
                [InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]]
        await q.edit_message_text("👑 ADMIN PANEL", reply_markup=InlineKeyboardMarkup(rows))
    elif q.data == "stats" and uid == ADMIN_ID:
        await q.edit_message_text(f"📊 Foydalanuvchilar: {len(load_users())} ta", reply_markup=main_menu(uid))
    elif q.data == "cheklar" and uid == ADMIN_ID:
        await q.edit_message_text("🧾 Yangi cheklar yo'q.", reply_markup=main_menu(uid))
    elif q.data == "marketing" and uid == ADMIN_ID:
        waiting_marketing.add(uid)
        await q.message.reply_text("📣 Marketing matnini yozib yuboring, hammaga boradi:")

async def text_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid in waiting_marketing and uid == ADMIN_ID:
        waiting_marketing.discard(uid); sent = 0
        for u in load_users():
            try:
                await ctx.bot.send_message(u, update.message.text); sent += 1
            except:
                pass
        await update.message.reply_text(f"✅ Yuborildi: {sent} kishiga")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    print("Bot ishga tushdi")
    app.run_polling()

if __name__ == "__main__":
    main()
