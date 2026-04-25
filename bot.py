import os
import random
import json
from groq import Groq
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

# ===================== CONFIG =====================
BOT_TOKEN = os.environ.get("BOT_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

# ===================== PRESET QUESTIONS =====================
user_data = {}

FUNNY_QUESTIONS = [
    {
        "q": "🍌 Mera lamba hai, peela hai, aur log mujhe khate waqt aankhein band kar lete hain... main kya hoon?",
        "options": ["🍌 Kela", "🌽 Makka", "🥒 Khira", "🍋 Nimbu"],
        "answer": 0,
        "explanation": "Haha! Kela hi tha bhai! 😂 Dimag saaf rakho!"
    },
    {
        "q": "💦 Main raat ko aata hoon, subah gayab ho jaata hoon, aur log mujhe dekh ke excited ho jaate hain... main kya hoon?",
        "options": ["🌙 Sapna", "💧 Oos (Dew)", "⭐ Tara", "🌧️ Baarish"],
        "answer": 1,
        "explanation": "Oos (Morning dew) tha! Subah ghas pe dikhta hai! 😏"
    },
    {
        "q": "🕳️ Jitna zyada daalte ho, utna chota hota jaata hoon... main kya hoon?",
        "options": ["🕳️ Khadda", "💼 Bag", "🎒 Backpack", "📦 Dabba"],
        "answer": 0,
        "explanation": "Khadda! Jitni mitti daalenge, utna bharta jaayega! 😂"
    },
    {
        "q": "🍑 Main naram hoon, round hoon, aur log mujhe dono haathon se pakadna pasand karte hain... main kya hoon?",
        "options": ["🍑 Aadoo (Peach)", "⚽ Football", "🏀 Basketball", "🫐 Blueberry"],
        "answer": 0,
        "explanation": "Aadoo (Peach) tha bhai! 😂 Dimag ki safai karo!"
    },
    {
        "q": "🌵 Main desert mein rehta hoon, kaante hain mere paas, par andar se ekdum juicy hoon... main kya hoon?",
        "options": ["🌵 Cactus", "🦂 Bichchoo", "🐍 Saamp", "🪨 Patthar"],
        "answer": 0,
        "explanation": "Cactus! Andar se pani hota hai! 😄"
    },
    {
        "q": "💎 Log mujhe apni ungliyon pe pehante hain, main bahut tight fit hota hoon... main kya hoon?",
        "options": ["💍 Ring", "🧤 Gloves", "💅 Nail Polish", "🩹 Bandaid"],
        "answer": 0,
        "explanation": "Ring! 💍 Fashion ring ya engagement ring! 😂"
    },
    {
        "q": "🎯 Jab main khada hoon toh 6 inch ka hoon, jab baith jaata hoon toh 2 inch... main kya hoon?",
        "options": ["🐕 Kutta", "🪑 Kursi", "🐸 Mendhak", "🧦 Moja"],
        "answer": 0,
        "explanation": "Kutta! Khada ho toh lamba, baitha ho toh chota! 😂"
    },
    {
        "q": "🌶️ Main laal hoon, teekhaa hoon, log mujhe munh mein daalne ke baad paani maangte hain... main kya hoon?",
        "options": ["🌶️ Mirchi", "🍅 Tamatar", "🍎 Seb", "🫑 Shimla Mirch"],
        "answer": 0,
        "explanation": "Mirchi! 🌶️ Teekhaa tha na? 😂"
    },
    {
        "q": "🪥 Main subah aur raat dono waqt kaam aata hoon, geela hota hoon, munh mein jaata hoon... main kya hoon?",
        "options": ["🪥 Toothbrush", "🥄 Chamach", "🍭 Lollipop", "🎤 Mic"],
        "answer": 0,
        "explanation": "Toothbrush! Subah shaam dant saaf karo! 😄"
    },
    {
        "q": "🎪 Main raat ko nikalta hoon, logon ko bahut pareshaan karta hoon, subah gayab ho jaata hoon... main kya hoon?",
        "options": ["🌙 Chaand", "🎆 Fireworks", "🦟 Machchar", "👻 Bhoot"],
        "answer": 2,
        "explanation": "Machchar! 🦟 Raat ko aata hai tang karta hai, subaah gayab! 😂"
    },
]

# ===================== HELPERS =====================
def get_user(user_id):
    if user_id not in user_data:
        user_data[user_id] = {
            "score": 0, "coins": 100, "wager": 10,
            "streak": 0, "total_games": 0, "current_q": None,
        }
    return user_data[user_id]

def get_ai_question():
    try:
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {
                    "role": "system",
                    "content": "Tu funny quiz master hai. Double meaning sawal banao jisme answer ekdum innocent ho. SIRF JSON do, koi extra text nahi: {\"q\":\"sawal\",\"options\":[\"op1\",\"op2\",\"op3\",\"op4\"],\"answer\":0,\"explanation\":\"funny explanation\"} Hindi mein, emojis use karo."
                },
                {"role": "user", "content": "Ek naya funny double meaning question banao"}
            ],
            temperature=1.0, max_tokens=300,
        )
        text = response.choices[0].message.content.strip()
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text.strip())
    except Exception as e:
        print(f"AI Error: {e}")
        return random.choice(FUNNY_QUESTIONS)

# ===================== COMMANDS =====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    get_user(user.id)
    text = f"""
🎪✨ *FUNNY QUIZ BOT MEIN SWAGAT!* ✨🎪

Namaste *{user.first_name}* ji! 😄🙏

Main hoon tera *Mast Quiz Master* 🎭
Sawal sunke sharmao mat...
Answer ekdum innocent hoga! 😏😂

━━━━━━━━━━━━━━━━━━━━━
🎮 *COMMANDS:*
━━━━━━━━━━━━━━━━━━━━━
▶️ /play — Quiz shuru karo
💰 /wager [amount] — Bet lagao
📊 /score — Apna score dekho
🏆 /leaderboard — Top players
🪙 /coins — Wallet dekho
❓ /help — Help dekho
🔄 /reset — Fresh start karo
━━━━━━━━━━━━━━━━━━━━━
🔥 *STREAK BONUS:*
3️⃣ Streak = 1.5x coins
5️⃣ Streak = 2x coins
🔟 Streak = 3x coins 🤑
━━━━━━━━━━━━━━━━━━━━━
🪙 Starting Coins: *100*
💰 Default Wager: *10 coins*
━━━━━━━━━━━━━━━━━━━━━

Taiyaar ho? /play likho! 🚀😂
"""
    await update.message.reply_text(text, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
🆘 *HELP CENTER* 🆘

━━━━━━━━━━━━━━━━━━━━━
▶️ /play → Funny question aayega
💰 /wager 50 → 50 coins ki bet
📊 /score → Tera full stats
🏆 /leaderboard → Top 5 players
🪙 /coins → Wallet balance
🔄 /reset → 100 coins se dobara shuru
━━━━━━━━━━━━━━━━━━━━━
🔥 *STREAK BONUS:*
3️⃣ = 1.5x | 5️⃣ = 2x | 🔟 = 3x
━━━━━━━━━━━━━━━━━━━━━
😏 Sawal sunke sharmao mat!
Answer hamesha innocent hota hai 😂
"""
    await update.message.reply_text(text, parse_mode="Markdown")


async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ud = get_user(user_id)

    if ud["coins"] <= 0:
        await update.message.reply_text(
            "😭 *Bhai tere paas coins nahi bache!*\n\n/reset karo aur 100 coins se shuru karo! 😄",
            parse_mode="Markdown"
        )
        return

    await update.message.reply_text(
        "🤔 *Ek mast sawal soch raha hoon...* ⏳\n_Dimag taiyaar rakho!_ 😏",
        parse_mode="Markdown"
    )

    q_data = get_ai_question() if random.random() > 0.5 else random.choice(FUNNY_QUESTIONS)
    ud["current_q"] = q_data
    ud["total_games"] += 1

    wager = min(ud["wager"], ud["coins"])
    streak_msg = ""
    if ud["streak"] >= 10:
        streak_msg = "🔥🔥🔥 *10x STREAK! 3x BONUS!*"
    elif ud["streak"] >= 5:
        streak_msg = "🔥🔥 *5x STREAK! 2x BONUS!*"
    elif ud["streak"] >= 3:
        streak_msg = "🔥 *3x STREAK! 1.5x BONUS!*"

    keyboard = [[InlineKeyboardButton(opt, callback_data=f"ans_{i}")] for i, opt in enumerate(q_data["options"])]

    text = f"""
😏 *QUESTION #{ud['total_games']}* 😏

━━━━━━━━━━━━━━━━━━━━━
{q_data['q']}
━━━━━━━━━━━━━━━━━━━━━
💰 *Wager:* {wager} coins
🪙 *Balance:* {ud['coins']} coins
🔥 *Streak:* {ud['streak']}
{streak_msg}

⬇️ *Jawab chuno:*
"""
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    ud = get_user(user_id)

    if ud["current_q"] is None:
        await query.edit_message_text("❌ Pehle /play likho!")
        return

    chosen = int(query.data.split("_")[1])
    correct = ud["current_q"]["answer"]
    explanation = ud["current_q"]["explanation"]
    wager = min(ud["wager"], ud["coins"])

    multiplier = 3.0 if ud["streak"] >= 10 else 2.0 if ud["streak"] >= 5 else 1.5 if ud["streak"] >= 3 else 1.0

    if chosen == correct:
        earned = int(wager * multiplier)
        ud["coins"] += earned
        ud["score"] += 1
        ud["streak"] += 1

        streak_msg = ""
        if ud["streak"] >= 10:
            streak_msg = "🏆 *LEGEND STREAK! 3x COINS!*"
        elif ud["streak"] >= 5:
            streak_msg = "🔥 *FIRE STREAK! 2x COINS!*"
        elif ud["streak"] >= 3:
            streak_msg = "⚡ *HOT STREAK! 1.5x COINS!*"

        text = f"""
✅ *BILKUL SAHI JAWAB!* ✅

😂 {explanation}

━━━━━━━━━━━━━━━━━━━━━
💰 *+{earned} coins* jite! *(x{multiplier})*
🪙 *Balance:* {ud['coins']} coins
🔥 *Streak:* {ud['streak']}
{streak_msg}
━━━━━━━━━━━━━━━━━━━━━
/play karo aur aur jito! 🎮
"""
    else:
        ud["coins"] -= wager
        ud["streak"] = 0
        correct_ans = ud["current_q"]["options"][correct]
        text = f"""
❌ *GALAT JAWAB!* ❌

😭 {explanation}

✅ *Sahi jawab tha:* {correct_ans}

━━━━━━━━━━━━━━━━━━━━━
💸 *-{wager} coins* gaye!
🪙 *Balance:* {ud['coins']} coins
💔 *Streak khatam!* Back to 0
━━━━━━━━━━━━━━━━━━━━━
Himmat mat haaro! /play karo! 💪
"""

    ud["current_q"] = None
    await query.edit_message_text(text, parse_mode="Markdown")


async def wager_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ud = get_user(user_id)

    if not context.args:
        await update.message.reply_text(
            f"💰 *WAGER SET KARO*\n\nCurrent: *{ud['wager']} coins*\nBalance: *{ud['coins']} coins*\n\nUse: `/wager 50`\nMin: 5 | Max: {ud['coins']}",
            parse_mode="Markdown"
        )
        return
    try:
        amount = int(context.args[0])
        if amount < 5:
            await update.message.reply_text("❌ Minimum *5 coins* chahiye!", parse_mode="Markdown")
        elif amount > ud["coins"]:
            await update.message.reply_text(f"❌ Sirf *{ud['coins']} coins* hain tere paas! 😭", parse_mode="Markdown")
        else:
            ud["wager"] = amount
            await update.message.reply_text(f"✅ *Wager set!*\n💰 Wager: *{amount} coins*\n🪙 Balance: *{ud['coins']} coins*\n\nAb /play karo! 🎮", parse_mode="Markdown")
    except ValueError:
        await update.message.reply_text("❌ Sirf number daalo! Example: `/wager 50`", parse_mode="Markdown")


async def score_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = update.effective_user
    ud = get_user(user_id)

    accuracy = round((ud["score"] / ud["total_games"]) * 100, 1) if ud["total_games"] > 0 else 0
    rank = "🏆 Legend" if ud["score"] >= 50 else "💎 Diamond" if ud["score"] >= 25 else "🥇 Gold" if ud["score"] >= 10 else "🥈 Silver" if ud["score"] >= 5 else "🐣 Beginner"

    text = f"""
📊 *{user.first_name} KA REPORT CARD* 📊

━━━━━━━━━━━━━━━━━━━━━
{rank}
━━━━━━━━━━━━━━━━━━━━━
✅ *Sahi Jawab:* {ud['score']}
🎮 *Total Games:* {ud['total_games']}
🎯 *Accuracy:* {accuracy}%
🔥 *Streak:* {ud['streak']}
🪙 *Coins:* {ud['coins']}
💰 *Wager:* {ud['wager']}
━━━━━━━━━━━━━━━━━━━━━
{"🔥 Teri streak mast hai!" if ud['streak'] >= 3 else "💪 Streak banao, bonus pao!"}
"""
    await update.message.reply_text(text, parse_mode="Markdown")


async def coins_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ud = get_user(user_id)
    status = "🤑 Bhai tu ameer hai!" if ud['coins'] >= 500 else "💸 Khelo aur jito!" if ud['coins'] >= 50 else "😭 Coins kam ho rahe hain!"
    await update.message.reply_text(
        f"🪙 *TERA WALLET*\n\n━━━━━━━━━━━━━━━━━━━━━\n💰 *Balance:* {ud['coins']} coins\n🎯 *Wager:* {ud['wager']} coins\n🔥 *Streak:* {ud['streak']}\n━━━━━━━━━━━━━━━━━━━━━\n{status}\n\n/play karo aur coins jito! 🎮",
        parse_mode="Markdown"
    )


async def leaderboard_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_data:
        await update.message.reply_text("🏆 Abhi koi players nahi! Pehle /play karo! 🎮", parse_mode="Markdown")
        return

    sorted_users = sorted(user_data.items(), key=lambda x: x[1]["coins"], reverse=True)[:5]
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    text = "🏆 *TOP PLAYERS LEADERBOARD* 🏆\n\n━━━━━━━━━━━━━━━━━━━━━\n"
    for i, (uid, data) in enumerate(sorted_users):
        text += f"{medals[i]} *Player {i+1}*\n   🪙 {data['coins']} coins | ✅ {data['score']} score | 🔥 {data['streak']} streak\n\n"
    text += "━━━━━━━━━━━━━━━━━━━━━\n/play karo aur leaderboard pe aao! 🚀"
    await update.message.reply_text(text, parse_mode="Markdown")


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data[user_id] = {"score": 0, "coins": 100, "wager": 10, "streak": 0, "total_games": 0, "current_q": None}
    await update.message.reply_text(
        "🔄 *GAME RESET!* 🔄\n\n✅ Fresh start!\n🪙 *100 coins* mil gaye!\n💰 *Wager:* 10 coins\n\nAb /play karo! 🎮😄",
        parse_mode="Markdown"
    )


# ===================== MAIN =====================
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("play", play))
    app.add_handler(CommandHandler("wager", wager_command))
    app.add_handler(CommandHandler("score", score_command))
    app.add_handler(CommandHandler("coins", coins_command))
    app.add_handler(CommandHandler("leaderboard", leaderboard_command))
    app.add_handler(CommandHandler("reset", reset_command))
    app.add_handler(CallbackQueryHandler(handle_answer, pattern="^ans_"))
    print("🎮 Funny Quiz Bot chal raha hai! 🚀")
    app.run_polling()

if __name__ == "__main__":
    main()
