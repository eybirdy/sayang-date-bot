# Sayang Date Machine 💘

## Setup

### 1. Create the bot
Message `@BotFather` on Telegram and run:

`/newbot`

Copy the token.

### 2. Install

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Paste your BotFather token into `.env`.

### 3. First run

```powershell
.\.venv\Scripts\python.exe bot.py
```

Message your bot from YOUR account:

`/admin`

It will return your Telegram chat ID.

Put it into `.env`:

```env
ADMIN_CHAT_ID=123456789
```

Restart the bot.

Now whenever Sayang either:
- locks in one of the quiz dates, or
- types his own date idea,

the bot privately sends the answer to your Telegram account.

### 4. Send the bot to him

Send:

`https://t.me/YOUR_BOT_USERNAME`

He presses Start.

## Note

Keep `.env` private. It contains your bot token.
