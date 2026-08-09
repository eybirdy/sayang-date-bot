import os
import random
from collections import defaultdict

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
PARTNER_NAME = os.getenv("PARTNER_NAME", "Sayang")

# Put YOUR Telegram chat ID here after running /admin once.
# Leave blank initially.
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "").strip()


DATES = {
    "science": {
        "name": "🧪 Science Centre Singapore",
        "hint": "Touch things, press buttons and activate brain cells.",
        "url": "https://www.science.edu.sg/",
        "reveal": (
            "🧪 *Science Centre Singapore*\n\n"
            "Interactive exhibits, random facts, buttons we probably should not press "
            "but definitely will, and us pretending we understand everything."
        ),
    },
    "imba": {
        "name": "🎬 IMBA Theatre",
        "hint": "Immersive art, huge visuals and main-character energy.",
        "url": "https://www.gardensbythebay.com.sg/en/things-to-do/imba-theatre.html",
        "reveal": (
            "🎬 *IMBA Theatre*\n\n"
            "Big immersive visuals, art, storytelling and a very valid excuse for "
            "Ayang and me to stare at pretty things together."
        ),
    },
    "minecraft": {
        "name": "⛏️ Minecraft Experience: Villager Rescue",
        "hint": "A real-life Minecraft rescue mission at Mandai.",
        "url": "https://www.minecraftexperience.com/singapore/",
        "reveal": (
            "⛏️ *Minecraft Experience: Villager Rescue*\n\n"
            "Sayang, the villagers apparently need us. We have to explore, complete "
            "a mission and hopefully not embarrass ourselves in front of block people."
        ),
    },
    "exploria": {
        "name": "🌿 Exploria @ Mandai",
        "hint": "Indoor digital nature worlds, dinosaurs and immersive environments.",
        "url": "https://www.mandai.com/en/exploria.html",
        "reveal": (
            "🌿 *Exploria @ Mandai*\n\n"
            "Immersive digital nature worlds, strange environments and us exploring "
            "the planet without actually having to fight Singapore weather."
        ),
    },
    "coach": {
        "name": "☕ The Coach Coffee Shop @ RWS",
        "hint": "Coffee, sweet treats and a cute Sentosa/RWS stop.",
        "url": "https://singapore.coach.com/coach-coffee-shop",
        "reveal": (
            "☕ *The Coach Coffee Shop @ Resorts World Sentosa*\n\n"
            "Coffee, sweet treats, cute photos and quality Sayang time. "
            "Very low risk of me falling into the sea."
        ),
    },
    "framed": {
        "name": "🕵️ FRAMED: A Murder Mystery",
        "hint": "Solve clues together around National Gallery Singapore.",
        "url": "https://www.nationalgallery.sg/sg/en/workshops/framed-a-murder-mystery-at-national-gallery-singapore.html",
        "reveal": (
            "🕵️ *FRAMED: A Murder Mystery @ National Gallery Singapore*\n\n"
            "We have been accused of a crime. Very rude. We now have to solve clues, "
            "clear our names and find out which one of us is actually useful under pressure."
        ),
    },
    "hydrodash": {
        "name": "🌊 HydroDash @ Sentosa",
        "hint": "Floating obstacle course. Water. Chaos. Betrayal.",
        "url": "https://www.thepalawansentosa.com/hydrodash/",
        "reveal": (
            "🌊 *HydroDash @ Sentosa*\n\n"
            "A floating obstacle course, water, falling down and me absolutely "
            "using Ayang as a stability aid."
        ),
    },
}


QUESTIONS = [
    {
        "text": (
            "💌 *Question 1/5*\n\n"
            "Tomorrow's date needs a genre. What are we starring in?"
        ),
        "answers": [
            ("🧠 Two geniuses doing important research", {"science": 3, "framed": 1}),
            ("🎮 Side quest with questionable competence", {"minecraft": 3, "exploria": 1}),
            ("🎬 Pretty visuals, minimal suffering", {"imba": 3, "coach": 1}),
            ("🕵️ Crime. Clues. Allegations.", {"framed": 4}),
            ("🌊 Physical comedy, but we're the victims", {"hydrodash": 4}),
            ("☕ Soft-life episode", {"coach": 4}),
            ("🌿 David Attenborough but make it digital", {"exploria": 4}),
        ],
    },
    {
        "text": (
            "💌 *Question 2/5*\n\n"
            "Pick tomorrow's unofficial dress code.\n\n"
            "_Hint: one option may involve getting VERY wet 👀_"
        ),
        "answers": [
            ("👟 Comfy shoes. We may have a mission.", {"minecraft": 2, "exploria": 2, "science": 1, "framed": 1}),
            ("✨ Cute enough for photos", {"coach": 3, "imba": 2, "framed": 1}),
            ("🩳 Clothes I am willing to sacrifice to water", {"hydrodash": 5}),
            ("🧥 AIR-CON IS MY LOVE LANGUAGE", {"imba": 2, "exploria": 2, "science": 2}),
        ],
    },
    {
        "text": (
            "💌 *Question 3/5*\n\n"
            "A mysterious stranger gives us ONE objective. Which one are you accepting?\n\n"
            "_These are suspiciously specific for no reason._"
        ),
        "answers": [
            ("🔬 Touch everything until science happens", {"science": 5}),
            ("🖼️ Enter another world without leaving SG", {"imba": 4, "exploria": 1}),
            ("⛏️ Please. The square villagers need us.", {"minecraft": 5}),
            ("🦖 Explore weird worlds without becoming mosquito food", {"exploria": 5}),
            ("🍰 Investigate coffee and desserts thoroughly", {"coach": 5}),
            ("🔎 Clear our names by solving suspicious clues", {"framed": 5}),
            ("🏃 Cross an obstacle course without betraying each other", {"hydrodash": 5}),
        ],
    },
    {
        "text": (
            "💌 *Question 4/5*\n\n"
            "How much energy are you donating to this relationship tomorrow? 😌"
        ),
        "answers": [
            ("🛋️ 20% — I love you from a seated position", {"coach": 3, "imba": 2}),
            ("🚶 50% — walking and exploring is acceptable", {"science": 2, "exploria": 2, "framed": 2}),
            ("🎮 70% — give me tasks and objectives", {"minecraft": 3, "framed": 2}),
            ("🔥 100% — make me regret saying this", {"hydrodash": 5}),
        ],
    },
    {
        "text": (
            "💌 *FINAL QUESTION*\n\n"
            "What would make you say:\n"
            "“okay wait this is actually cute”?"
        ),
        "answers": [
            ("😂 We spend half the date laughing at each other", {"hydrodash": 3, "minecraft": 2, "science": 1}),
            ("🤝 We actually have to work together", {"framed": 3, "minecraft": 3}),
            ("🥹 Wander around and enjoy something pretty", {"imba": 3, "exploria": 2}),
            ("☕ Talk, eat and be annoying together", {"coach": 5}),
            ("🤓 Learn random stuff and tell each other dumb facts", {"science": 5, "exploria": 1}),
        ],
    },
]


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💘 Find our date", callback_data="start_quiz")],
        [InlineKeyboardButton("👀 See all choices", callback_data="all_ideas")],
        [InlineKeyboardButton("✍️ I already have an idea", callback_data="custom_idea")],
    ])


def answer_keyboard(question_index):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(label, callback_data=f"answer:{question_index}:{i}")]
        for i, (label, _) in enumerate(QUESTIONS[question_index]["answers"])
    ])


def result_keyboard(date_id):
    date = DATES[date_id]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 See this date", url=date["url"])],
        [InlineKeyboardButton("💖 Ayang chooses this", callback_data=f"accept:{date_id}")],
        [InlineKeyboardButton("👀 See all other choices", callback_data="all_ideas")],
        [InlineKeyboardButton("✍️ Ayang has his own idea", callback_data="custom_idea")],
        [InlineKeyboardButton("🎲 Reroll result", callback_data="reroll")],
        [InlineKeyboardButton("🔁 Retake quiz", callback_data="start_quiz")],
    ])


def browse_keyboard():
    rows = []
    for date_id, date in DATES.items():
        rows.append([
            InlineKeyboardButton(date["name"], callback_data=f"details:{date_id}")
        ])

    rows += [
        [InlineKeyboardButton("✍️ I have my own idea", callback_data="custom_idea")],
        [InlineKeyboardButton("🔁 Take the quiz", callback_data="start_quiz")],
    ]
    return InlineKeyboardMarkup(rows)


async def notify_admin(context, text):
    if not ADMIN_CHAT_ID:
        return False

    try:
        await context.bot.send_message(
            chat_id=int(ADMIN_CHAT_ID),
            text=text,
            parse_mode="Markdown",
        )
        return True
    except Exception as exc:
        print(f"Could not notify admin: {exc}")
        return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    text = (
        "💕 *THE EXTREMELY SCIENTIFIC DATE DECISION MACHINE™*\n\n"
        f"Hello {PARTNER_NAME} 😌\n\n"
        "You have been selected for a highly confidential experiment to determine "
        "what we should do tomorrow.\n\n"
        "There are no wrong answers.\n"
        "There are, however, answers I may judge you for.\n\n"
        "What would Ayang like to do?"
    )

    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )


async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    await update.message.reply_text(
        "🔐 *Admin setup*\n\n"
        f"Your Telegram chat ID is:\n`{chat_id}`\n\n"
        "Put this into your `.env` file:\n"
        f"`ADMIN_CHAT_ID={chat_id}`\n\n"
        "Then restart the bot.",
        parse_mode="Markdown",
    )


async def quiz_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data.clear()
    context.user_data["scores"] = defaultdict(int)
    context.user_data["answers"] = []

    await query.edit_message_text(
        QUESTIONS[0]["text"],
        parse_mode="Markdown",
        reply_markup=answer_keyboard(0),
    )


async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    _, q_raw, a_raw = query.data.split(":")
    q_index = int(q_raw)
    answer_index = int(a_raw)

    answers_so_far = context.user_data.get("answers", [])
    if q_index != len(answers_so_far):
        return

    label, points = QUESTIONS[q_index]["answers"][answer_index]
    scores = context.user_data.setdefault("scores", defaultdict(int))

    for date_id, points_to_add in points.items():
        scores[date_id] += points_to_add

    answers_so_far.append(label)
    context.user_data["answers"] = answers_so_far

    next_index = q_index + 1

    if next_index < len(QUESTIONS):
        await query.edit_message_text(
            QUESTIONS[next_index]["text"],
            parse_mode="Markdown",
            reply_markup=answer_keyboard(next_index),
        )
        return

    await reveal_result(query, context)


def ranked_dates(scores):
    return sorted(
        DATES.keys(),
        key=lambda date_id: (scores.get(date_id, 0), random.random()),
        reverse=True,
    )


async def reveal_result(query, context):
    scores = context.user_data.get("scores", {})
    ranking = ranked_dates(scores)

    winner = ranking[0]
    context.user_data["ranking"] = ranking
    context.user_data["reroll_index"] = 0

    date = DATES[winner]

    text = (
        "🔬 *ANALYSING AYANG'S ANSWERS...*\n"
        "██████████ 100%\n\n"
        "💘 *THE DATE MACHINE HAS SPOKEN*\n\n"
        f"{date['reveal']}\n\n"
        f"💭 _{date['hint']}_\n\n"
        "But the machine recognises that Sayang has free will 😔\n\n"
        "You can open the link, see every other option, reroll, "
        "or tell me what you actually want to do."
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=result_keyboard(winner),
    )


async def reroll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("The machine is reconsidering your life choices…")

    ranking = context.user_data.get("ranking")
    if not ranking:
        await quiz_start(update, context)
        return

    index = (context.user_data.get("reroll_index", 0) + 1) % len(ranking)
    context.user_data["reroll_index"] = index

    date_id = ranking[index]
    date = DATES[date_id]

    text = (
        "🎲 *FINE. THE MACHINE HAS BEEN BRIBED.*\n\n"
        f"{date['reveal']}\n\n"
        f"💭 _{date['hint']}_\n\n"
        "Better, Ayang? 👀"
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=result_keyboard(date_id),
    )


async def accept(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("DATE LOCKED IN 💘")

    _, date_id = query.data.split(":", 1)
    date = DATES[date_id]

    user = query.from_user
    person = user.full_name or user.username or str(user.id)

    await notify_admin(
        context,
        (
            "💘 *AYANG PICKED A DATE*\n\n"
            f"👤 {person}\n"
            f"💖 {date['name']}\n\n"
            "The Date Planning Committee has received the decision."
        ),
    )

    text = (
        "💖 *DATE LOCKED IN*\n\n"
        f"{date['name']}\n\n"
        "Okay Sayanggg 😌💘\n"
        "Choice received by the Date Planning Committee.\n\n"
        "You may now relax while I pretend this entire system was necessary."
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 View the date", url=date["url"])],
            [InlineKeyboardButton("👀 Wait, show me the others", callback_data="all_ideas")],
            [InlineKeyboardButton("✍️ Actually I have another idea", callback_data="custom_idea")],
        ]),
    )


async def show_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    lines = [
        "👀 *THE NOT-SO-SECRET DATE MENU*",
        "",
        "Tap any one to see what it actually is:",
        "",
    ]

    for date in DATES.values():
        lines.append(f"{date['name']}")
        lines.append(f"_{date['hint']}_")
        lines.append("")

    lines.append("None of these? Ayang can submit his own proposal 😌")

    await query.edit_message_text(
        "\n".join(lines),
        parse_mode="Markdown",
        reply_markup=browse_keyboard(),
    )


async def details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    _, date_id = query.data.split(":", 1)
    date = DATES[date_id]

    text = (
        f"{date['reveal']}\n\n"
        f"💭 _{date['hint']}_\n\n"
        "Interested, Sayang?"
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 Open official page", url=date["url"])],
            [InlineKeyboardButton("💖 Choose this", callback_data=f"accept:{date_id}")],
            [InlineKeyboardButton("⬅️ Back to all choices", callback_data="all_ideas")],
            [InlineKeyboardButton("✍️ I have my own idea", callback_data="custom_idea")],
        ]),
    )


async def custom_idea(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data["awaiting_custom_idea"] = True

    await query.edit_message_text(
        (
            "✍️ *OOOO AYANG HAS HIS OWN IDEA 👀*\n\n"
            "Okay Sayang, tell me what you wanna do instead.\n\n"
            "It can be a place, activity, food, combination of things, "
            "or literally whatever you're feeling.\n\n"
            "Just type your idea below ↓"
        ),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("❌ Never mind", callback_data="all_ideas")]
        ]),
    )


async def receive_custom_idea(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("awaiting_custom_idea"):
        return

    idea = update.message.text.strip()

    if not idea:
        return

    context.user_data["awaiting_custom_idea"] = False
    context.user_data["custom_idea"] = idea

    user = update.effective_user
    person = user.full_name or user.username or str(user.id)

    sent = await notify_admin(
        context,
        (
            "📝 *AYANG SUBMITTED HIS OWN DATE IDEA*\n\n"
            f"👤 {person}\n\n"
            f"💡 {idea}\n\n"
            "Please forward this proposal to the Date Planning Committee immediately."
        ),
    )

    admin_note = (
        "I have secretly forwarded this proposal to the Date Planning Committee 😌"
        if sent
        else
        "Proposal saved here 😌"
    )

    await update.message.reply_text(
        (
            "📝 *AYANG HAS SUBMITTED A PROPOSAL*\n\n"
            f"💡 _{idea}_\n\n"
            f"{admin_note}\n\n"
            "Your submission will be reviewed with extreme seriousness "
            "and absolutely no bias whatsoever 💘"
        ),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("👀 See our original choices", callback_data="all_ideas")],
            [InlineKeyboardButton("🔁 Take the quiz", callback_data="start_quiz")],
        ]),
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await start(update, context)


def run():
    if not TOKEN:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is missing. "
            "Copy .env.example to .env and paste your BotFather token."
        )

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("quiz", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CommandHandler("admin", admin))

    app.add_handler(CallbackQueryHandler(quiz_start, pattern=r"^start_quiz$"))
    app.add_handler(CallbackQueryHandler(answer, pattern=r"^answer:\d+:\d+$"))
    app.add_handler(CallbackQueryHandler(reroll, pattern=r"^reroll$"))
    app.add_handler(CallbackQueryHandler(accept, pattern=r"^accept:"))
    app.add_handler(CallbackQueryHandler(show_all, pattern=r"^all_ideas$"))
    app.add_handler(CallbackQueryHandler(details, pattern=r"^details:"))
    app.add_handler(CallbackQueryHandler(custom_idea, pattern=r"^custom_idea$"))

    # Must come after command handlers.
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, receive_custom_idea)
    )

    print("Date bot is running. Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    run()
