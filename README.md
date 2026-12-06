# Funny Ping Bot — for Lucas

When someone @mentions the bot in a server, it replies with a random funny line.
It also responds to `!ping`.

## Setup in the Discord Developer Portal
1. Open your application > **Bot**
2. Under **Privileged Gateway Intents**, turn ON **Message Content Intent**
3. Copy the Bot Token (Bot page > Reset Token). This is NOT the Client Secret.

## Invite the bot to a server
Developer Portal > OAuth2 > URL Generator
- Scopes: `bot`
- Bot Permissions: `Send Messages`, `Read Message History`, `View Channel`
Open the generated URL and add it to your test server.

## Run it
```bash
pip install -r requirements.txt
DISCORD_TOKEN=your_bot_token_here python bot.py
```
Or put `DISCORD_TOKEN=...` in a `.env` file next to bot.py (never commit that file).

You should see `Logged in as <your bot>` — then @mention it in Discord.
