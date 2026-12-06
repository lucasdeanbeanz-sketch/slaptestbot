import os
import random

import discord
from discord.ext import commands

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# Funny replies used when someone @mentions the bot
FUNNY_REPLIES = [
    "You rang? I was in the middle of a very important nap. 😴",
    "Ping received. Pong delivered. Professionalism: questionable.",
    "I have been summoned! ...Do you have snacks?",
    "Bold of you to ping me before my coffee. Bold.",
    "Ah yes, a ping. My favorite form of cardio.",
    "I live! And I brought absolutely zero useful information with me.",
    "You pinged me, so legally we're friends now.",
    "Beep boop — wait, sorry, wrong impression. I'm cool, I swear.",
    "Summoning complete. Please rate your demon 5 stars.",
    "I was today years old when that ping ruined my peace and quiet.",
    "Ping me again and I might just start charging rent.",
    "At your service! Terms and conditions apply. I made them up just now.",
    "You had me at @mention.",
    "Reporting for duty, boss. What's the mission?",
    "Ping? I prefer to think of it as a high-five through the internet.",
]

TOKEN = (os.environ.get("DISCORD_TOKEN") or "").strip()
# discord.py adds the "Bot " prefix itself, so strip it if it was included by mistake
if TOKEN.lower().startswith("bot "):
    TOKEN = TOKEN[4:].strip()
if not TOKEN:
    raise SystemExit("Missing DISCORD_TOKEN environment variable. Set it to your bot token and try again.")

intents = discord.Intents.default()
intents.message_content = True  # Must also be enabled in the Developer Portal (Privileged Gateway Intents)

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    # Set a visible online presence (green dot)
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Activity(type=discord.ActivityType.listening, name="for pings"),
    )
    print(f"Logged in as {bot.user} (id={bot.user.id})")
    print("Ready — mention me in a server to test it!")


@bot.event
async def on_message(message: discord.Message):
    # Ignore our own messages and other bots
    if message.author.bot:
        return

    # If the bot itself is @mentioned, reply with something funny
    if bot.user is not None and bot.user in message.mentions:
        reply = random.choice(FUNNY_REPLIES)
        await message.reply(reply)
        return

    # Let !commands still work
    await bot.process_commands(message)


@bot.command(name="ping")
async def ping(ctx: commands.Context):
    """Simple test command: !ping"""
    await ctx.reply(random.choice(FUNNY_REPLIES))


if __name__ == "__main__":
    bot.run(TOKEN)
