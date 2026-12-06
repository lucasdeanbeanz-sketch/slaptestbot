# SlapBot — Slap Hut VR

Discord bot for the **Slap Hut VR** server. It welcomes new members and gives
staff moderation commands that are triggered by @mentioning the bot (no slash
commands).

## What it does

- **Welcomes** — when a member joins, it posts in the welcome channel:
  "👋 Welcome @user to **Slap Hut VR**! Make yourself at home."
- **Moderation by mention** — staff @mention the bot with a command:
  - `@SlapBot warn @user reason` — warn a member
  - `@SlapBot kick @user reason` — kick a member
  - `@SlapBot ban @user reason` — ban a member
  - `@SlapBot timeout @user 10m reason` — timeout a member (durations: `30s`, `10m`, `2h`, `1d`; default 10m)
  - `@SlapBot help` — list the commands (also shown when the bot is mentioned with no/unknown command)
- For every action the bot **DMs the member first** (naming the moderator and
  the reason), then carries out the action, confirms in the channel, and logs
  it to the staff-logs channel.
- The person running a command must hold the matching Discord permission
  (warn/timeout → Moderate Members, kick → Kick Members, ban → Ban Members),
  and members can't be actioned at or above the moderator's own top role.
- Presence: **Listening to Slap Hut**.

Currently hosted on Wispbyte (free plan).

## Make your own version

This project is open source under the **MIT License** (see `LICENSE`) — you're
free to copy it, change it, and run your own version, as long as you keep the
copyright and license notice with it.

To use it on your own server, change the two channel IDs at the top of
`bot.py` to your own channels:

- `WELCOME_CHANNEL_ID` — where join welcomes are posted
- `STAFF_LOG_CHANNEL_ID` — where moderation actions are logged

SlapBot was originally created by **Lucas (cann_gt)** for Slap Hut VR.

## Setup in the Discord Developer Portal

1. Open your application > **Bot**
2. Under **Privileged Gateway Intents**, turn ON **Server Members Intent** and
   **Message Content Intent**
3. Copy the Bot Token (Bot page > Reset Token). This is NOT the Client Secret.

## Invite the bot to a server

Developer Portal > OAuth2 > URL Generator

- Scopes: `bot`
- Bot Permissions: Administrator (or at least: Send Messages, Read Message
  History, View Channel, Kick Members, Ban Members, Moderate Members,
  Manage Messages)

Open the generated URL and add it to your server.

## Run it

```bash
pip install -r requirements.txt
DISCORD_TOKEN=your_bot_token_here python bot.py
```

Or put `DISCORD_TOKEN=...` (bare token, no `Bot ` prefix) in a `.env` file
next to bot.py — never commit that file.

You should see `Logged in as SlapBot#4038` and
`Ready — welcomes on, mention-based mod commands on!`
