# Deploy SlapTestBot so it shows ONLINE 24/7

This version uses discord.py and a real Gateway connection, so Discord
shows the green online dot, with the status "Listening for pings".
When someone @mentions it, it replies with a random funny line.

## Before you deploy — Developer Portal check
1. discord.com/developers/applications > SlapTestBot > Bot
2. Privileged Gateway Intents: turn ON "Message Content Intent"
3. If you reset the token during setup, use the NEW token below.

## Option A — Railway (recommended, easiest)
Railway deploys from GitHub, so the code needs to be in a GitHub repo first.

1. Create a free account at railway.app (sign in with GitHub is easiest)
2. Create a free account at github.com if you don't have one
3. GitHub > New repository (e.g. "slaptestbot") > upload all files in this
   folder EXCEPT .env, .venv, __pycache__, and any .log files
   (bot.py, requirements.txt, Procfile, runtime.txt, README.md, DEPLOY.md)
4. Railway > New Project > Deploy from GitHub repo > pick "slaptestbot"
5. Open the service > Variables > New Variable:
   - Name: DISCORD_TOKEN
   - Value: your bot token, BARE — no "Bot " in front of it, no quotes
     (the code strips "Bot " if you add it by mistake)
6. Settings: if Railway asks for a start command, use: python bot.py
7. Watch Deployments > View Logs. Success looks like:
   "Logged in as SlapTestBot" — then check Discord: green dot, online.

Cost note: Railway's free trial / hobby pricing changes — check the
plan shown at signup before deploying. A tiny bot like this uses very
little, but a worker that runs 24/7 is not always on a free tier.

## Option B — Render
1. Put the code in GitHub as in Option A, steps 2-3
2. render.com > New > Background Worker > connect the repo
   (the included render.yaml sets this up)
3. Environment: add DISCORD_TOKEN (bare token, see above)
4. Create the worker and watch Logs for "Logged in as SlapTestBot"
Note: Background Workers on Render are a paid instance type.

## Option C — Your own computer (free, online only while it runs)
Windows / Mac / Linux, with Python 3.11+ installed:
```
pip install -r requirements.txt
```
Create a file named .env next to bot.py containing one line:
```
DISCORD_TOKEN=your_bare_bot_token_here
```
Then run:
```
python bot.py
```
Leave that window open — closing it takes the bot offline.

## Troubleshooting
- "PrivilegedIntentsRequired" in logs: Message Content Intent is off (see top)
- "LoginFailure / 401": token is wrong or was reset — generate a fresh
  Bot token and update DISCORD_TOKEN on the host, then redeploy/restart
- Bot online but not replying: it must be in the server (it already is,
  in Slap Hut VR) and have Send Messages / Read Message History there
