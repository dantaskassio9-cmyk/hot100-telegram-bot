from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import requests, json, os

BOT_TOKEN = "AAGO6rqwsGn5xzzf-lZ5O6Bv2fgdI6FvRSk
"
LASTFM_API_KEY = "65bd773efcd6e763f969054e09e03741"
DB_FILE = "groups.json"

def load():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 *Hot 100 Bot*\n\n"
        "1️⃣ Conecte seu Last.fm:\n"
        "`/setlastfm usuario`\n\n"
        "2️⃣ Gere o ranking do grupo:\n"
        "`/hot100`\n",
        parse_mode="Markdown"
    )

async def setlastfm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Use: /setlastfm usuario")
        return

    chat = str(update.effective_chat.id)
    user = str(update.effective_user.id)
    lastfm = context.args[0]

    data = load()
    data.setdefault(chat, {})
    data[chat][user] = lastfm
    save(data)

    await update.message.reply_text(f"✅ Last.fm conectado: *{lastfm}*", parse_mode="Markdown")

async def hot100(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = str(update.effective_chat.id)
    data = load()

    if chat not in data or not data[chat]:
        await update.message.reply_text("😢 Ninguém conectou o Last.fm ainda.")
        return

    points = {}

    for user in data[chat].values():
        r = requests.get(
            "https://ws.audioscrobbler.com/2.0/",
            params={
                "method": "user.gettoptracks",
                "user": user,
                "api_key": LASTFM_API_KEY,
                "format": "json",
                "period": "7day",
                "limit": 100
            }
        ).json()

        for i, t in enumerate(r["toptracks"]["track"]):
            score = 100 - i
            key = f"{t['artist']['name']} — {t['name']}"
            points[key] = points.get(key, 0) + score

    chart = sorted(points.items(), key=lambda x: x[1], reverse=True)[:100]

    msg = "🔥 *HOT 100 — SEMANA* 🔥\n\n"
    for i, (track, score) in enumerate(chart, 1):
        msg += f"{i}. {track} — *{score} pts*\n"

    await update.message.reply_text(msg, parse_mode="Markdown")

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("setlastfm", setlastfm))
app.add_handler(CommandHandler("hot100", hot100))

print("🤖 Bot pronto e rodando!")
app.run_polling()
