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
        "hint": "Nearby us! Boleh touch2 things, press buttons and activate brain cells.",
        "url": "https://www.science.edu.sg/",
        "reveal": (
            "🧪 *Science Centre Singapore*\n\n"
            "Interactive exhibits, random facts, buttons we probably should not press "
            "but definitely will, and us pretending we understand everything."
        ),
    },
    "imba": {
        "name": "🎬 IMBA Theatre",
        "hint": "MBS area; Immersive art, huge visuals and main-character energy.",
        "url": "https://www.gardensbythebay.com.sg/en/things-to-do/imba-theatre.html",
        "reveal": (
            "🎬 *IMBA Theatre*\n\n"
            "Big immersive visuals, art, storytelling and a very valid excuse for "
            "kiteorang to stare2 at pretty things together."
        ),
    },
    "minecraft": {
        "name": "⛏️ Minecraft Experience: Villager Rescue",
        "hint": "A real-life Minecraft rescue mission at Mandai.",
        "url": "https://www.minecraftexperience.com/singapore/",
        "reveal": (
            "⛏️ *Minecraft Experience: Villager Rescue*\n\n"
            "Boleh pretend2 we the heroes and the villagers need us. We explore, complete "
            "a mission."
        ),
    },
    "exploria": {
        "name": "🌿 Exploria @ Mandai",
        "hint": "Indoor digital nature worlds, dinosaurs and immersive environments.",
        "url": "https://www.mandai.com/en/exploria.html",
        "reveal": (
            "🌿 *Exploria @ Mandai*\n\n"
            "Immersive digital nature worlds, strange environments and us exploring "
            "the planet all in comfy air-con."
        ),
    },
    "coach": {
        "name": "☕ The Coach Coffee Shop @ RWS",
        "hint": "Coffee, sweet treats and a cute Sentosa/RWS stop.",
        "url": "https://singapore.coach.com/coach-coffee-shop",
        "reveal": (
            "☕ *The Coach Coffee Shop @ Resorts World Sentosa*\n\n"
            "Coffee, sweet treats, cute photos and quality Ayang time. "
        ),
    },
    "framed": {
        "name": "🕵️ FRAMED: A Murder Mystery",
        "hint": "Solve clues together around National Gallery Singapore.",
        "url": "https://www.nationalgallery.sg/sg/en/workshops/framed-a-murder-mystery-at-national-gallery-singapore.html",
        "reveal": (
            "🕵️ *FRAMED: A Murder Mystery @ National Gallery Singapore*\n\n"
            "Kiteorang have been accused of a crime. Macam sial. So now we have to solve clues, "
            "and clear our names."
        ),
    },
    "hydrodash": {
        "name": "🌊 HydroDash @ Sentosa",
        "hint": "Floating obstacle course. Water. Chaos. Betrayal.",
        "url": "https://www.thepalawansentosa.com/hydrodash/",
        "reveal": (
            "🌊 *HydroDash @ Sentosa*\n\n"
            "A floating obstacle course, water (syg nye fav), falling down and me absolutely "
            "wearing three life jackets."
        ),
    },
}


QUESTIONS = [
    {
        "text": (
            "💌 *Question 1/5*\n\n"
            "Sayaang I figured I make it handy dandy bot to help us decide besok where to go and what to do hehe. So what do you feel like doing?"
        ),
        "answers": [
            ("🧠 Two engineers doing important research", {"science": 3, "framed": 1}),
            ("🎮 Side game quest with questionable competence", {"minecraft": 3, "exploria": 1}),
            ("🎬 Pretty visuals, minimal suffering, amek gambar vibes", {"imba": 3, "coach": 1}),
            ("🕵️ Crime. Clues. Allegations.", {"framed": 4}),
            ("🌊 Ombak rindu bcs I rindu you, but ya ombak and waves", {"hydrodash": 4}),
            ("☕ Chill2 but bougee a bit gitu", {"coach": 4}),
            ("🌿 David Attenborough but make it digital gtu", {"exploria": 4}),
        ],
    },
    {
        "text": (
            "💌 *Question 2/5*\n\n"
            "Esok you nak pakai outfit ape? Mcm lawa2 or casual2 gtu?\n\n"
            "_Hint: one option may involve getting VERY wet_"
        ),
        "answers": [
            ("👟 Comfy walking shoes. We may have a mission.", {"minecraft": 2, "exploria": 2, "science": 1, "framed": 1}),
            ("✨ Cute enough for photos gitu", {"coach": 3, "imba": 2, "framed": 1}),
            ("🩳 Clothes I am willing to sacrifice to water", {"hydrodash": 5}),
            ("🧥 AYANG NAK AIRCON? Actually the rest also mostly air-con la but this one rly rly aircon kot.", {"imba": 2, "exploria": 2, "science": 2}),
        ],
    },
    {
        "text": (
            "💌 *Question 3/5*\n\n"
            "Ade weirdo asked us for ONE objective. Which one you nak?\n\n"
        ),
        "answers": [
            ("🔬 Touch everything until science happens", {"science": 5}),
            ("🖼️ Enter another world without leaving SG", {"imba": 4, "exploria": 1}),
            ("⛏️ Please. The minecraft villagers need us.", {"minecraft": 5}),
            ("🦖 Explore weird worlds without becoming mosquito food", {"exploria": 5}),
            ("🍰 Investigate coffee and desserts thoroughly", {"coach": 5}),
            ("🔎 Clear our names by solving suspicious clues", {"framed": 5}),
            ("🏃 Cross an obstacle course without betraying each other", {"hydrodash": 5}),
        ],
    },
    {
        "text": (
            "💌 *Question 4/5*\n\n"
            "How much energy are you willing to output to this relationship tomorrow? 😌"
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
            "“okay wait this one actually cute”?"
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
        [InlineKeyboardButton("💘 Let's pick our date", callback_data="start_quiz")],
        [InlineKeyboardButton("👀 See all choices", callback_data="all_ideas")],
        [InlineKeyboardButton("✍️ I got my own idea (choose this if u tak nak any of the ideas haha)", callback_data="custom_idea")],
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
        [InlineKeyboardButton("💖 I choose this one LESGO", callback_data=f"accept:{date_id}")],
        [InlineKeyboardButton("👀 See the other choices", callback_data="all_ideas")],
        [InlineKeyboardButton("✍️ Ayang ada idea sendiri? Pick this", callback_data="custom_idea")],
        [InlineKeyboardButton("🎲 Reroll result", callback_data="reroll")],
        [InlineKeyboardButton("🔁 Redo the quiz", callback_data="start_quiz")],
    ])


def browse_keyboard():
    rows = []
    for date_id, date in DATES.items():
        rows.append([
            InlineKeyboardButton(date["name"], callback_data=f"details:{date_id}")
        ])

    rows += [
        [InlineKeyboardButton("✍️ Ayang ada idea sendiri? Pick this", callback_data="custom_idea")],
        [InlineKeyboardButton("🔁 Do the quiz", callback_data="start_quiz")],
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
        "💕\n\n"
        f"Hi {PARTNER_NAME} 😌\n\n"
        "Ayang have been chosen to do this quiz to determine"
        "what we gon do tomorrow.\n\n"
        "Sooooo, Ayang nak buat apa?"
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
        "🔬 *ANALYSING YOUR ANSWER...*\n"
        "██████████ 100%\n\n"
        "💘 *RESULTS*\n\n"
        f"{date['reveal']}\n\n"
        f"💭 _{date['hint']}_\n\n"
        "Eh but of course you boleh choose something else tkpe je hehe\n\n"
        "Ayang boleh open the links, tengok pilihan lain, reroll, "
        "atau just let me know apa yang you actually nak buat."
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=result_keyboard(winner),
    )


async def reroll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("Rethinking balik your life choices...")

    ranking = context.user_data.get("ranking")
    if not ranking:
        await quiz_start(update, context)
        return

    index = (context.user_data.get("reroll_index", 0) + 1) % len(ranking)
    context.user_data["reroll_index"] = index

    date_id = ranking[index]
    date = DATES[date_id]

    text = (
        "🎲 *OKAY FINE. WE CUBE TRY YG THIS.*\n\n"
        f"{date['reveal']}\n\n"
        f"💭 _{date['hint']}_\n\n"
        "Yang ni better tak, Ayang? 👀"
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=result_keyboard(date_id),
    )


async def accept(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("LESGOOOOOOO 💘")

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
            "Your sayang has received the results and will proceed with planning for tomorrow. So ayang just relax2 je."
        ),
    )

    text = (
        "💖 *LESGOOOOOOOO*\n\n"
        f"{date['name']}\n\n"
        "Okay Sayaaaaaanggg \n"
        "Your syg has received your answer.\n\n"
        "Now ayang just sit back and relax ok and tmr we happy2 go out."
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 Tengok date ni", url=date["url"])],
            [InlineKeyboardButton("👀 Eh wait, tengok yang lain", callback_data="all_ideas")],
            [InlineKeyboardButton("✍️ Actually I ada idea lain", callback_data="custom_idea")],
        ]),
    )


async def show_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    lines = [
        "*THE NOT-SO-SECRET DATE MENU*",
        "",
        "Choose any one to see the details:",
        "",
    ]

    for date in DATES.values():
        lines.append(f"{date['name']}")
        lines.append(f"_{date['hint']}_")
        lines.append("")

    lines.append("Do any of these not interest you? Ayang boleh submit idea you jugak if have hehe")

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
        "Macam mana, Sayang? Nak tak?"
    )

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 Open official page", url=date["url"])],
            [InlineKeyboardButton("💖 I want this", callback_data=f"accept:{date_id}")],
            [InlineKeyboardButton("⬅️ Go back to all choicec", callback_data="all_ideas")],
            [InlineKeyboardButton("✍️ I got other ideas", callback_data="custom_idea")],
        ]),
    )


async def custom_idea(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data["awaiting_custom_idea"] = True

    await query.edit_message_text(
        (
            "✍️ *OOOO AYANG HAS HIS OWN IDEA 👀*\n\n"
            "Okay Sayang, just let me know je you nak buat ape.\n\n"
            "Type je idea below ↓"
        ),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("❌ Takpe uh tak jadi", callback_data="all_ideas")]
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
            "Will forward to your man (hopefully)."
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
            "Your submission will be reviewed with consideration "
            "and absolutely no bias whatsoever"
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
