import discord
from discord.ext import commands
import asyncio
import os

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

castle_sessions = {}

@bot.event
async def on_ready():
    print(f"Castle Bot is ready. Logged in as {bot.user}")

def build_castle_pattern(word):
    parts = [word[:i+1] for i in range(len(word))]
    parts += parts[-2::-1]  # build down
    return parts

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    channel = message.channel
    content = message.content.strip()

    if content.lower().startswith("castle time!"):
        if channel.id in castle_sessions:
            await channel.send("A castle is already being built here! 🧱")
            return

        parts = content.split()
        if len(parts) < 3:
            await channel.send("Please include a word like: `castle time! spaghetti`")
            return

        word = parts[2]
        author = message.author
        pattern = build_castle_pattern(word.lower())

        await channel.send(f"🏰 Castle time has started for `{word}`!\n{author.mention}, begin building!")

        castle_sessions[channel.id] = {
            "author": author.id,
            "pattern": pattern,
            "progress": 0
        }

        def check(m):
            return m.channel == channel

        try:
            while castle_sessions[channel.id]["progress"] < len(pattern):
                msg = await bot.wait_for("message", timeout=30.0, check=check)
                session = castle_sessions[channel.id]

                if msg.author.id != session["author"]:
                    try:
                        await msg.delete()
                        await msg.channel.send(f"{msg.author.mention}, don't interrupt! 🛑 1-minute timeout.")
                        await msg.author.timeout(discord.utils.utcnow() + discord.timedelta(seconds=60))
                    except:
                        pass
                    continue

                expected = session["pattern"][session["progress"]]
                if msg.content.lower() != expected:
                    await msg.channel.send(f"{msg.author.mention}, wrong move! ❌ 1-minute timeout.")
                    await msg.author.timeout(discord.utils.utcnow() + discord.timedelta(seconds=60))
                    del castle_sessions[channel.id]
                    return

                session["progress"] += 1

            await channel.send(f"🎉 {author.mention} finished the castle perfectly! Respect 🧱")

        except asyncio.TimeoutError:
            await channel.send(f"{author.mention}, you took too long ⏱️ Castle failed.")
        finally:
            if channel.id in castle_sessions:
                del castle_sessions[channel.id]

    await bot.process_commands(message)

# Lancer le bot avec le token
bot.run(os.getenv("TOKEN"))
