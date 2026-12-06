import os
import re
from datetime import timedelta

import discord
from discord.ext import commands

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

TOKEN = (os.environ.get("DISCORD_TOKEN") or "").strip()
# discord.py adds the "Bot " prefix itself, so strip it if it was included by mistake
if TOKEN.lower().startswith("bot "):
    TOKEN = TOKEN[4:].strip()
if not TOKEN:
    raise SystemExit("Missing DISCORD_TOKEN environment variable. Set it to your bot token and try again.")

# Slap Hut VR channel IDs
WELCOME_CHANNEL_ID = 1578537980833042442  # 👋・welcome
STAFF_LOG_CHANNEL_ID = 1578538947200684242  # 📝・staff-logs

intents = discord.Intents.default()
intents.message_content = True  # Must also be enabled in the Developer Portal (Privileged Gateway Intents)
intents.members = True  # Server Members Intent — must also be enabled in the Developer Portal

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Activity(type=discord.ActivityType.listening, name="Slap Hut"),
    )
    print(f"Logged in as {bot.user} (id={bot.user.id})")
    print("Ready — welcomes on, mention-based mod commands on!")


# ---------- Welcome ----------

@bot.event
async def on_member_join(member: discord.Member):
    channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
    if channel is None:
        return
    await channel.send(
        f"👋 Welcome {member.mention} to **Slap Hut VR**! Make yourself at home."
    )


# ---------- Moderation by mention ----------
# Usage (staff only): @SlapTestBot <action> <@user> [duration] [reason]
#   warn    @user reason
#   kick    @user reason
#   ban     @user reason
#   timeout @user 10m reason   (durations like 30s, 10m, 2h, 1d — default 10m)
# The actioned user gets a DM naming the moderator and the reason.

HELP_TEXT = (
    "**Mod commands** (staff only) — ping me, then tell me what to do:\n"
    "• `@SlapTestBot warn @user reason`\n"
    "• `@SlapTestBot kick @user reason`\n"
    "• `@SlapTestBot ban @user reason`\n"
    "• `@SlapTestBot timeout @user 10m reason` (30s / 10m / 2h / 1d)\n"
    "The user gets a DM saying which moderator did it and why."
)

# action -> (permission attribute on guild_permissions, display name)
ACTIONS = {
    "warn": ("moderate_members", "warned"),
    "kick": ("kick_members", "kicked"),
    "ban": ("ban_members", "banned"),
    "timeout": ("moderate_members", "timed out"),
    "mute": ("moderate_members", "timed out"),
}

DURATION_RE = re.compile(r"^(\d+)\s*([smhd])$", re.IGNORECASE)
UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def parse_duration(token: str):
    m = DURATION_RE.match(token or "")
    if not m:
        return None
    return timedelta(seconds=int(m.group(1)) * UNIT_SECONDS[m.group(2).lower()])


async def log_action(guild: discord.Guild, text: str):
    channel = guild.get_channel(STAFF_LOG_CHANNEL_ID)
    if channel is not None:
        try:
            await channel.send(text)
        except discord.HTTPException:
            pass


async def dm_user(user: discord.Member, text: str) -> bool:
    try:
        await user.send(text)
        return True
    except (discord.Forbidden, discord.HTTPException):
        return False


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    if message.guild is None:
        return

    # Only respond when the bot itself is @mentioned
    if bot.user is None or bot.user not in message.mentions:
        await bot.process_commands(message)
        return

    # Strip the bot mention(s) out of the text
    content = message.content
    for mention_text in (f"<@{bot.user.id}>", f"<@!{bot.user.id}>"):
        content = content.replace(mention_text, " ")
    content = content.strip()

    if not content:
        await message.reply(HELP_TEXT)
        return

    parts = content.split()
    action = parts[0].lower()

    if action in ("help", "commands"):
        await message.reply(HELP_TEXT)
        return

    if action not in ACTIONS:
        await message.reply(
            f"I don't know how to do `{action}` (yet).\n{HELP_TEXT}"
        )
        return

    perm_attr, past_tense = ACTIONS[action]
    moderator: discord.Member = message.author

    # Permission check: the person ordering must actually hold the matching power
    if not getattr(moderator.guild_permissions, perm_attr, False):
        await message.reply(
            f"⛔ {moderator.mention}, you don't have permission to {action} members."
        )
        return

    # Target: first mentioned member who isn't the bot
    targets = [m for m in message.mentions if m.id != bot.user.id and not m.bot]
    if not targets:
        await message.reply(
            f"Who should I {action}? Ping them too, like: `@SlapTestBot {action} @user reason`"
        )
        return
    target = targets[0]

    if target.id == moderator.id:
        await message.reply("You can't moderate yourself 😅")
        return

    # Hierarchy: can't moderate someone at or above your own highest role (owner excepted)
    if (
        moderator.id != message.guild.owner_id
        and target.top_role >= moderator.top_role
    ):
        await message.reply(
            f"⛔ {target.mention} is at or above your role, so you can't {action} them."
        )
        return

    # Everything after the action word and the target mention is the reason,
    # except a leading duration token for timeouts.
    rest = content[len(parts[0]):]
    for mention_text in (f"<@{target.id}>", f"<@!{target.id}>"):
        rest = rest.replace(mention_text, " ")
    rest = rest.strip()

    duration = None
    duration_label = ""
    if action in ("timeout", "mute"):
        tokens = rest.split(maxsplit=1)
        parsed = parse_duration(tokens[0]) if tokens else None
        if parsed is not None:
            duration = parsed
            duration_label = tokens[0].lower()
            rest = tokens[1] if len(tokens) > 1 else ""
        else:
            duration = timedelta(minutes=10)
            duration_label = "10m"

    reason = rest.strip() or "No reason given"

    guild_name = message.guild.name
    if action == "warn":
        dm_text = (
            f"⚠️ You were **warned** in **{guild_name}**.\n"
            f"Moderator: {moderator} ({moderator.mention})\n"
            f"Reason: {reason}"
        )
    elif action == "kick":
        dm_text = (
            f"👢 You were **kicked** from **{guild_name}**.\n"
            f"Moderator: {moderator} ({moderator.mention})\n"
            f"Reason: {reason}"
        )
    elif action == "ban":
        dm_text = (
            f"🔨 You were **banned** from **{guild_name}**.\n"
            f"Moderator: {moderator} ({moderator.mention})\n"
            f"Reason: {reason}"
        )
    else:  # timeout / mute
        dm_text = (
            f"⏱️ You were **timed out** in **{guild_name}** for **{duration_label}**.\n"
            f"Moderator: {moderator} ({moderator.mention})\n"
            f"Reason: {reason}"
        )

    # DM first for kick/ban — after they leave the server we may not be able to DM them
    dm_sent = await dm_user(target, dm_text)

    try:
        if action == "warn":
            pass  # warn = DM + log only, no server-side punishment
        elif action == "kick":
            await target.kick(reason=f"By {moderator}: {reason}")
        elif action == "ban":
            await target.ban(reason=f"By {moderator}: {reason}", delete_message_seconds=0)
        else:
            await target.timeout(duration, reason=f"By {moderator}: {reason}")
    except discord.Forbidden:
        await message.reply(
            f"⛔ I couldn't {action} {target.mention} — Discord refused (their role may be above mine)."
        )
        return
    except discord.HTTPException as exc:
        await message.reply(f"⛔ Something went wrong trying to {action} {target.mention}: {exc}")
        return

    extra = "" if dm_sent else " (I couldn't DM them — their DMs may be closed)"
    if action in ("timeout", "mute"):
        confirm = f"⏱️ {target.mention} has been **timed out** for **{duration_label}** by {moderator.mention}. Reason: {reason}{extra}"
    else:
        confirm = f"✅ {target.mention} has been **{past_tense}** by {moderator.mention}. Reason: {reason}{extra}"
    await message.reply(confirm)
    await log_action(
        message.guild,
        f"🛡️ **{action.upper()}** — Target: {target} ({target.mention}) | Moderator: {moderator} ({moderator.mention})"
        + (f" | Duration: {duration_label}" if action in ("timeout", "mute") else "")
        + f" | Reason: {reason}",
    )


if __name__ == "__main__":
    bot.run(TOKEN)
