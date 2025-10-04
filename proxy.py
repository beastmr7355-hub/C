# ai_bot_v0.py
import os
import telebot
from dotenv import load_dotenv
import threading
import time
import random
import openai  # v0.28.0 compatible

# -------- LOAD .ENV -------- #
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

bot = telebot.TeleBot(TOKEN)
openai.api_key = OPENAI_API_KEY

personal_welcome = "Hello! Main aapka personal AI assistant hoon ❤️"
gc_welcome = "Welcome {name}! I know hamesha yahan hai 😊"

bot_gcs = []
bot_users = []

# -------- GPT AI REPLY (v0.28.0) -------- #
def generate_reply(user_text):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role":"system", "content":"You are a friendly and polite AI Telegram assistant named 'I know'."},
                {"role":"user", "content": user_text}
            ],
            max_tokens=150
        )
        return response.choices[0].message.content
    except Exception as e:
        print("OpenAI Error:", e)
        return "Sorry, thoda busy hoon. Baad me reply karunga 😅"

# -------- WELCOME -------- #
@bot.message_handler(content_types=['new_chat_members'])
def new_member_welcome(message):
    if message.chat.id not in bot_gcs:
        bot_gcs.append(message.chat.id)
    for user in message.new_chat_members:
        bot.send_message(message.chat.id, gc_welcome.format(name=user.first_name))

# -------- REPLY DM & GC -------- #
@bot.message_handler(func=lambda m: True)
def reply_messages(message):
    if message.from_user.id not in bot_users:
        bot_users.append(message.from_user.id)

    text = message.text.strip() if message.text else ""
    text_lower = text.lower()

    # Check "i know"
    if "i know" in text_lower:
        if text_lower.replace("i know","").strip() == "":
            bot.send_message(message.chat.id, "Haan! Main yahan hoon 😊")
            return
        else:
            text = text_lower.replace("i know","").strip()

    if text:
        reply = generate_reply(text)
        bot.send_message(message.chat.id, reply)

# -------- OWNER-ONLY COMMANDS -------- #
def is_owner(user_id):
    return user_id == OWNER_ID

@bot.message_handler(commands=['help'])
def help_command(message):
    help_text = f"""
I know Bot Commands:

/help - Show this message
/broadcast <msg> - Broadcast message (owner only)
/setwelcome <msg> - Personal welcome message (owner only)
/gcwelcome <msg> - Group welcome message (owner only)
/users - Show users & GCs (owner only)
"""
    bot.send_message(message.chat.id, help_text)

@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if not is_owner(message.from_user.id):
        bot.send_message(message.chat.id, "Sirf owner hi broadcast kar sakta hai 😇")
        return
    msg = message.text.replace("/broadcast","").strip()
    if msg:
        for user_id in bot_users:
            try:
                bot.send_message(user_id, f"📢 Broadcast: {msg}")
            except:
                pass
        bot.send_message(message.chat.id, "Broadcast bhej diya ✅")
    else:
        bot.send_message(message.chat.id, "Message daalein broadcast ke liye!")

@bot.message_handler(commands=['setwelcome'])
def set_personal_welcome(message):
    global personal_welcome
    if not is_owner(message.from_user.id):
        bot.send_message(message.chat.id, "Sirf owner hi set kar sakta hai 😇")
        return
    msg = message.text.replace("/setwelcome","").strip()
    if msg:
        personal_welcome = msg
        bot.send_message(message.chat.id, "Personal welcome message set ✅")
    else:
        bot.send_message(message.chat.id, "Message daalein!")

@bot.message_handler(commands=['gcwelcome'])
def set_gc_welcome(message):
    global gc_welcome
    if not is_owner(message.from_user.id):
        bot.send_message(message.chat.id, "Sirf owner hi set kar sakta hai 😇")
        return
    msg = message.text.replace("/gcwelcome","").strip()
    if msg:
        gc_welcome = msg
        bot.send_message(message.chat.id, "GC welcome message set ✅")
    else:
        bot.send_message(message.chat.id, "Message daalein!")

@bot.message_handler(commands=['users'])
def show_users(message):
    if not is_owner(message.from_user.id):
        bot.send_message(message.chat.id, "Sirf owner hi dekh sakta hai 😇")
        return
    bot.send_message(message.chat.id, f"Users: {len(bot_users)}\nGCs: {len(bot_gcs)}")

# -------- PROACTIVE MESSAGES -------- #
def proactive_messages():
    while True:
        if bot_gcs:
            for gc_id in bot_gcs:
                try:
                    messages = [
                        "Hello doston! Kaise ho sab? 😊",
                        "I know yahan hai! Batao kya chal raha hai? 😎",
                        "Mast din ho aaj! 🌟",
                        "Koi interesting baat share karo! 😇"
                    ]
                    msg = random.choice(messages)
                    bot.send_message(gc_id, msg)
                except:
                    pass
        time.sleep(random.randint(480, 720))  # 8–12 min interval

threading.Thread(target=proactive_messages, daemon=True).start()

# -------- RUN BOT -------- #
bot.infinity_polling()