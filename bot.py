import discord
from discord.ext import commands

TOKEN = ""
OWNER_ID = 1070055502714781757

PREFIX = "!"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True


# ================= BOT SETUP =================

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)


# ================= LOAD COGS =================

async def load_extensions():

    extensions = [
        "cogs.sell",
        "cogs.heists",
        "cogs.admin",
        "cogs.contracts",
        "cogs.economy",
        "cogs.fun",
        "cogs.personal",
        "cogs.work",
        "cogs.smuggle",
        "cogs.sail",
        "cogs.shop",
        "cogs.prison",
        "cogs.business",
        "cogs.labs",
        "cogs.help",
        "cogs.casino",
        "cogs.welcome",
        "cogs.tax",
        "cogs.ticket"
    ]

    for ext in extensions:

        try:
            await bot.load_extension(ext)
            print(f"Loaded: {ext}")

        except Exception as e:
            print(f"Failed to load {ext}: {e}")


# ================= LOAD COGS ON START =================

async def setup_hook():
    await load_extensions()

bot.setup_hook = setup_hook


# ================= EVENTS =================

@bot.event
async def on_ready():

    print(f"{bot.user} has connected to Discord!")

    print("Commands available:")
    for command in bot.commands:
        print(f"- {command.name}")


@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.CheckFailure):

        await ctx.send(
            f"{ctx.author.mention}, you cannot use commands in this channel."
        )

    elif isinstance(error, commands.CommandNotFound):

        embed = discord.Embed(
            description=f"❌ {ctx.author.mention}, that command does not exist.\nUse **!help** to see commands.",
            color=discord.Color.red()
        )

        await ctx.send(embed=embed)

    else:

        print(f"Unexpected error: {error}")


# ================= OWNER COMMANDS =================

@bot.check
def owner_only_commands(ctx):

    owner_commands = ["cheat", "op", "say"]

    if ctx.command and ctx.command.name in owner_commands:
        return ctx.author.id == OWNER_ID

    return True


# ================= RUN BOT =================

bot.run(TOKEN)