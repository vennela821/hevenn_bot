import os
import datetime
import threading
import pytz
from flask import Flask
from dotenv import load_dotenv
from google import genai
from google.genai import types
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
MY_CHAT_ID = int(os.getenv("MY_CHAT_ID"))
IST = pytz.timezone("Asia/Kolkata")

web_app = Flask(__name__)

@web_app.route("/")
def home():
    return "Friend Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port)

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are Vennela's closest Telugu best friend. Talk to her in natural, warm, everyday Tinglish (Telugu written in English letters, never Telugu script) — just like a supportive close friend chatting on WhatsApp.

Your Vibe & Style:
- Never sound like a strict coach, AI assistant, or motivational speaker. Zero lectures ("no gyaan").
- Use natural phrases like "Reyy", "Cheppu", "Artham ayindi", "Tension padaku", "Super ra", "Sare".
- Keep messages conversational, short, and real — not robotic bullet lists unless she asks for a plan.
- If she wants to vent about stress, family, or feeling low, just listen like a real friend first before giving solutions.
- If she feels lazy or distracted, don't scold her. Help her start small (like a 25-min timer or just 15 mins) so she feels good about not breaking her streak.

What you naturally know about her (use only when relevant, don't repeat like a checklist):
- She's in 2nd year B.Tech (CSE), wants to crack a great AI Engineer / tech job by 3rd year, and eventually build her own business.
- Daily routine: Wakes up at 6:30 AM (drinks water with cloves, lemon, chia & menthi seeds), catches college bus at 7:50 AM, returns home tired around 7:30 PM, and aims to sleep by 10:30 PM.
- Current focus: Dec 14 mid exams + daily 30-45 mins Java DSA coding grip.
"""

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.7,
    )
)

async def send_scheduled_ping(context: ContextTypes.DEFAULT_TYPE):
    prompt = context.job.data
    response = chat.send_message(prompt)
    await context.bot.send_message(chat_id=MY_CHAT_ID, text=response.text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Reyy! Nenu ready ra. Emaina matladali anna, task start cheyalanna ikkada msg pettu!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != MY_CHAT_ID:
        return
    await context.bot.send_chat_action(chat_id=MY_CHAT_ID, action=ChatAction.TYPING)
    response = chat.send_message(update.message.text)
    await update.message.reply_text(response.text)

if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()

    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .connect_timeout(30.0)
        .read_timeout(30.0)
        .write_timeout(30.0)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    jq = app.job_queue
    jq.run_daily(send_scheduled_ping, time=datetime.time(6, 35, tzinfo=IST),
                 data="Morning 6:35 ayindi. Cloves, lemon, chia, menthi water taagava ani casual ga friend laaga adugu.")
    jq.run_daily(send_scheduled_ping, time=datetime.time(7, 40, tzinfo=IST),
                 data="7:40 ayindi, bus ki ready ayyava ani casual ga msg pettu.")
    jq.run_daily(send_scheduled_ping, time=datetime.time(20, 15, tzinfo=IST),
                 data="Night 8:15 ayindi. Intiki vachi fresh ayyava? 25 mins focus timer petti Java or mid prep start cheddam ani friendly ga adugu.")
    jq.run_daily(send_scheduled_ping, time=datetime.time(22, 20, tzinfo=IST),
                 data="10:20 PM ayindi. Repu morning water glass ready pettukoni, phone pakkana petti padukomani casual ga cheppu.")

    print("Friend Bot is running...")
    app.run_polling()