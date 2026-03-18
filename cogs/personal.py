from discord.ext import commands
import discord
import traceback
import io
import contextlib

from utils.database_functions import (
    reset_user,
    reset_all_economy,
    update_user_balance,
    get_user_balance
)

OWNER_ID = 1070055502714781757


class Personal(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.last_error = None

    # ================= ERROR LISTENER =================

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        self.last_error = "".join(
            traceback.format_exception(type(error), error, error.__traceback__)
        )

    # ================= OWNER CHECK =================

    async def cog_check(self, ctx):
        return ctx.author.id == OWNER_ID

    # ================= OWNER HELP =================

    @commands.command(name="ownerhelp", aliases=["owner"])
    async def ownerhelp(self, ctx):

        embed = discord.Embed(title="👑 Owner Panel", color=discord.Color.gold())

        embed.add_field(
            name="💰 Economy",
            value=(
                "`!cheat <amount>`\n"
                "`!setbal @user <amount>`\n"
                "`!addbal @user <amount>`\n"
                "`!removebal @user <amount>`\n"
                "`!reset @user`\n"
                "`!reset confirm`"
            ),
            inline=False
        )

        embed.add_field(
            name="⚙ Dev",
            value=(
                "`!cogs`\n`!reload <cog>`\n`!reloadall`\n"
                "`!load <cog>`\n`!unload <cog>`\n"
                "`!eval <code>`\n`!logs`\n`!shutdown`"
            ),
            inline=False
        )

        embed.add_field(
            name="🛠 Utility",
            value="`!grant @user @role`\n`!userinfo @user`",
            inline=False
        )

        await ctx.send(embed=embed)

    # ================= USER INFO =================

    @commands.command()
    async def userinfo(self, ctx, member: discord.Member = None):
        member = member or ctx.author

        embed = discord.Embed(title="👤 User Info", color=discord.Color.blue())
        embed.add_field(name="User", value=member)
        embed.add_field(name="ID", value=member.id)
        embed.add_field(name="Created", value=member.created_at.strftime("%Y-%m-%d"))

        await ctx.send(embed=embed)

    # ================= ECONOMY =================

    @commands.command()
    async def cheat(self, ctx, amount: int):
        user_id = str(ctx.author.id)

        balance, bank = get_user_balance(user_id)
        bank += amount

        update_user_balance(user_id, balance, bank)

        await ctx.send(f"💰 Added **{amount:,}**")

    @commands.command()
    async def setbal(self, ctx, member: discord.Member, amount: int):
        update_user_balance(str(member.id), 0, amount)
        await ctx.send(f"💰 {member.mention} balance set to {amount:,}")

    @commands.command()
    async def addbal(self, ctx, member: discord.Member, amount: int):
        balance, bank = get_user_balance(str(member.id))
        update_user_balance(str(member.id), balance, bank + amount)
        await ctx.send(f"➕ Added {amount:,} to {member.mention}")

    @commands.command()
    async def removebal(self, ctx, member: discord.Member, amount: int):
        balance, bank = get_user_balance(str(member.id))
        update_user_balance(str(member.id), balance, max(0, bank - amount))
        await ctx.send(f"➖ Removed {amount:,} from {member.mention}")

    # ================= RESET =================

    @commands.command()
    async def reset(self, ctx, arg: str = None, member: discord.Member = None):

        # 💥 FULL RESET
        if arg == "confirm" and member is None:
            reset_all_economy()
            return await ctx.send("💥 **Full economy has been reset.**")

        # 👤 RESET USER
        if member:
            reset_user(str(member.id))
            return await ctx.send(f"⚠ Reset economy for {member.mention}")

        # ⚠ WARNING
        await ctx.send(
            "⚠ **This will reset the ENTIRE economy (money, labs, businesses, etc).**\n"
            "Type: `!reset confirm` to proceed.\n\n"
            "`!reset @user` → reset specific user"
        )

    # ================= ROLE =================

    @commands.command()
    async def grant(self, ctx, member: discord.Member, role: discord.Role):
        await member.add_roles(role)
        await ctx.send(f"✅ Gave {role.name} to {member.mention}")

    # ================= COGS =================

    @commands.command()
    async def cogs(self, ctx):
        loaded = list(self.bot.extensions.keys())
        await ctx.send("\n".join(loaded) or "No cogs loaded.")

    @commands.command()
    async def reload(self, ctx, cog: str):
        try:
            await self.bot.reload_extension(f"cogs.{cog}")
            await ctx.send(f"🔄 Reloaded {cog}")
        except Exception as e:
            await ctx.send(f"❌ {e}")

    @commands.command()
    async def reloadall(self, ctx):
        success = 0
        for ext in list(self.bot.extensions):
            try:
                await self.bot.reload_extension(ext)
                success += 1
            except:
                pass
        await ctx.send(f"🔄 Reloaded {success} cogs")

    @commands.command()
    async def load(self, ctx, cog: str):
        try:
            await self.bot.load_extension(f"cogs.{cog}")
            await ctx.send(f"📦 Loaded {cog}")
        except Exception as e:
            await ctx.send(f"❌ {e}")

    @commands.command()
    async def unload(self, ctx, cog: str):
        try:
            await self.bot.unload_extension(f"cogs.{cog}")
            await ctx.send(f"🗑 Unloaded {cog}")
        except Exception as e:
            await ctx.send(f"❌ {e}")

    # ================= EVAL =================

    @commands.command()
    async def eval(self, ctx, *, code: str):
        try:
            env = {"bot": self.bot, "ctx": ctx, "discord": discord}

            stdout = io.StringIO()

            with contextlib.redirect_stdout(stdout):
                exec(code, env)

            output = stdout.getvalue()

            await ctx.send(f"```py\n{output or 'No output'}\n```")

        except Exception as e:
            await ctx.send(f"❌ Error:\n```py\n{e}\n```")

    # ================= LOGS =================

    @commands.command()
    async def logs(self, ctx):
        if not self.last_error:
            return await ctx.send("No errors.")

        if len(self.last_error) > 1900:
            await ctx.send("Error too long, check console.")
        else:
            await ctx.send(f"```py\n{self.last_error}\n```")

    # ================= SHUTDOWN =================

    @commands.command()
    async def shutdown(self, ctx):
        await ctx.send("🛑 Shutting down...")
        await self.bot.close()


async def setup(bot):
    await bot.add_cog(Personal(bot))