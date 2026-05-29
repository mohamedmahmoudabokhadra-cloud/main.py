import telebot
from telebot import types
import json
import os

TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

ADMIN_ID = 868999453
REF_REWARD = 0.02
MIN_WITHDRAW = 0.1

DATA_FILE = "users.json"

# تحميل البيانات
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

# حفظ البيانات
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

users = load_data()

# إنشاء مستخدم
def create_user(user_id):
    if str(user_id) not in users:
        users[str(user_id)] = {
            "balance": 0,
            "referrals": 0,
            "invited_by": None
        }
        save_data(users)

# /start
@bot.message_handler(commands=['start'])
def start(message):

    user_id = str(message.from_user.id)
    create_user(user_id)

    args = message.text.split()

    if len(args) > 1:
        inviter = args[1]

        if inviter != user_id:
            if users[user_id]["invited_by"] is None:

                users[user_id]["invited_by"] = inviter

                create_user(inviter)

                users[inviter]["balance"] += REF_REWARD
                users[inviter]["referrals"] += 1

                save_data(users)

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    b1 = types.KeyboardButton("💰 رصيدي")
    b2 = types.KeyboardButton("👥 إحالاتي")
    b3 = types.KeyboardButton("🔗 رابط الإحالة")
    b4 = types.KeyboardButton("💸 سحب")

    markup.add(b1, b2)
    markup.add(b3, b4)

    bot.send_message(
        message.chat.id,
        "أهلا بك في البوت ❤️",
        reply_markup=markup
    )

# الرصيد
@bot.message_handler(func=lambda m: m.text == "💰 رصيدي")
def balance(message):

    user_id = str(message.from_user.id)

    bal = users[user_id]["balance"]

    bot.send_message(
        message.chat.id,
        f"💰 رصيدك الحالي: {bal}$"
    )

# الإحالات
@bot.message_handler(func=lambda m: m.text == "👥 إحالاتي")
def refs(message):

    user_id = str(message.from_user.id)

    refs = users[user_id]["referrals"]

    bot.send_message(
        message.chat.id,
        f"👥 عدد إحالاتك: {refs}"
    )

# رابط الإحالة
@bot.message_handler(func=lambda m: m.text == "🔗 رابط الإحالة")
def reflink(message):

    user_id = str(message.from_user.id)

    link = f"https://t.me/{bot.get_me().username}?start={user_id}"

    bot.send_message(
        message.chat.id,
        f"🔗 رابطك:\n{link}"
    )

# السحب
@bot.message_handler(func=lambda m: m.text == "💸 سحب")
def withdraw(message):

    user_id = str(message.from_user.id)

    balance = users[user_id]["balance"]

    if balance < MIN_WITHDRAW:
        bot.send_message(
            message.chat.id,
            "❌ الحد الأدنى للسحب هو 0.1$"
        )
        return

    msg = bot.send_message(
        message.chat.id,
        "📩 ارسل عنوان TON الخاص بك"
    )

    bot.register_next_step_handler(msg, get_wallet)

# استقبال المحفظة
def get_wallet(message):

    user_id = str(message.from_user.id)

    wallet = message.text

    balance = users[user_id]["balance"]

    bot.send_message(
        ADMIN_ID,
        f"""
💸 طلب سحب جديد

👤 ID: {user_id}

💰 الرصيد: {balance}$

🏦 عنوان TON:
{wallet}
"""
    )

    users[user_id]["balance"] = 0
    save_data(users)

    bot.send_message(
        message.chat.id,
        "✅ تم إرسال طلب السحب للإدارة"
    )

print("Bot Running...")
bot.infinity_polling()
