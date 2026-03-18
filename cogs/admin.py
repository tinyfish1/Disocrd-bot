from discord.ext import commands
import discord
from datetime import timedelta
import json
import os

OWNER_ID = 1070055502714781757
LOG_CHANNEL = 1481340579152527534
DATA_FILE = "admin_data.json"


class Admin(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.op_users = set()
        self.warns = {}

        self.load_data()

    # ================= DATA =================

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            self.save_data()
            return

        with open(DATA_FILE, "r") as f:
            data = json.load(f)

        self.op_users = set(data.get("ops", []))
        self.warns = data.get("warns", {})

    def save_data(self):
        data = {
            "ops": list(self.op_users),
            "warns": self.warns
        }

        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)

    # ================= PERMISSION CHECK =================

    def get_level(self, user):
        if user.id == OWNER_ID:
            return 3
        if user.id in self.op_users:
            return 2
        if user.guild_permissions.administrator:
            return 1
        return 0

    def can_punish(self, author, target):
        if author.id == target.id:
            return False
        return self.get_level(author) > self.get_level(target)

    async def cog_check(self, ctx):
        return self.get_level(ctx.author) > 0

    # ================= LOG SYSTEM =================

    async def log(self, ctx, action, member, reason=None):
        channel = ctx.guild.get_channel(LOG_CHANNEL)
        if not channel:
            return

        embed = discord.Embed(title="⚖ Moderation Action", color=discord.Color.red())
        embed.add_field(name="Action", value=action)
        embed.add_field(name="User", value=f"{member} ({member.id})")
        embed.add_field(name="Moderator", value=ctx.author.mention)

        if reason:
            embed.add_field(name="Reason", value=reason, inline=False)

        await channel.send(embed=embed)

    # ================= OP SYSTEM =================

    @commands.command()
    async def op(self, ctx, member: discord.Member):
        if ctx.author.id != OWNER_ID:
            return

        self.op_users.add(member.id)
        self.save_data()

        await ctx.send(f"🛡 {member.mention} is now **OP**.")

    @commands.command()
    async def deop(self, ctx, member: discord.Member):
        if ctx.author.id != OWNER_ID:
            return

        if member.id not in self.op_users:
            return await ctx.send("User is not OP.")

        self.op_users.remove(member.id)
        self.save_data()

        await ctx.send(f"❌ {member.mention} is no longer OP.")

    @commands.command()
    async def oplist(self, ctx):
        if ctx.author.id != OWNER_ID:
            return

        if not self.op_users:
            return await ctx.send("No OP users.")

        text = "\n".join([f"<@{uid}>" for uid in self.op_users])
        await ctx.send(embed=discord.Embed(title="🛡 OP Users", description=text))

    # ================= SAY =================

    @commands.command()
    async def say(self, ctx, channel: discord.TextChannel = None, *, text: str):

        if channel is None:
            channel = ctx.channel

        try:
            await ctx.message.delete()
        except:
            pass

        await channel.send(text)

    # ================= CLEAR =================

    @commands.command()
    async def clear(self, ctx, amount: int):
        await ctx.channel.purge(limit=amount + 1)
        msg = await ctx.send(f"🧹 Deleted {amount} messages.")
        await msg.delete(delay=3)

    # ================= KICK =================

    @commands.command()
    async def kick(self, ctx, member: discord.Member, *, reason=None):

        if not self.can_punish(ctx.author, member):
            return await ctx.send("❌ You cannot punish this user.")

        await member.kick(reason=reason)
        await ctx.send(f"👢 {member} kicked.")
        await self.log(ctx, "Kick", member, reason)

    # ================= BAN =================

    @commands.command()
    async def ban(self, ctx, member: discord.Member, *, reason=None):

        if ctx.author.id not in self.op_users and ctx.author.id != OWNER_ID:
            return

        if not self.can_punish(ctx.author, member):
            return await ctx.send("❌ You cannot punish this user.")

        await member.ban(reason=reason)
        await ctx.send(f"🔨 {member} banned.")
        await self.log(ctx, "Ban", member, reason)

    # ================= ADMIN PANEL =================

    @commands.command(name="admin", aliases=["modhelp"])
    async def admin_help(self, ctx):

        embed = discord.Embed(
            title="🛠 Admin Commands",
            description="Moderation system",
            color=discord.Color.red()
        )

        embed.add_field(
            name="👑 Owner",
            value="`!op` `!deop` `!oplist`",
            inline=False
        )

        embed.add_field(
            name="🛡 OP",
            value="`!ban`",
            inline=False
        )

        embed.add_field(
            name="🔧 Moderation",
            value=(
                "`!kick`\n`!mute`\n`!unmute`\n"
                "`!timeout`\n`!warn`\n`!history`\n"
                "`!clear`\n`!lock`\n`!unlock`\n`!slowmode`"
            ),
            inline=False
        )

        await ctx.send(embed=embed)

    # ================= SOFTBAN =================

    @commands.command()
    async def softban(self, ctx, member: discord.Member, *, reason=None):

        if not self.can_punish(ctx.author, member):
            return await ctx.send("❌ You cannot punish this user.")

        await member.ban(reason=reason, delete_message_days=1)
        await ctx.guild.unban(member)

        await ctx.send(f"⚠ {member} softbanned.")
        await self.log(ctx, "Softban", member, reason)

    # ================= UNBAN =================

    @commands.command()
    async def unban(self, ctx, user_id: int):

        user = await self.bot.fetch_user(user_id)
        await ctx.guild.unban(user)

        await ctx.send(f"✅ Unbanned {user}")

    # ================= TIMEOUT =================

    @commands.command()
    async def timeout(self, ctx, member: discord.Member, minutes: int):

        if not self.can_punish(ctx.author, member):
            return await ctx.send("❌ You cannot punish this user.")

        await member.edit(
            timed_out_until=discord.utils.utcnow() + timedelta(minutes=minutes)
        )

        await ctx.send(f"⏳ {member} timed out.")
        await self.log(ctx, "Timeout", member)

    # ================= MUTE =================

    @commands.command()
    async def mute(self, ctx, member: discord.Member):

        if not self.can_punish(ctx.author, member):
            return await ctx.send("❌ You cannot mute this user.")

        role = discord.utils.get(ctx.guild.roles, name="Muted")

        if not role:
            role = await ctx.guild.create_role(name="Muted")
            for channel in ctx.guild.channels:
                await channel.set_permissions(role, send_messages=False, speak=False)

        await member.add_roles(role)
        await ctx.send(f"🔇 {member} muted.")
        await self.log(ctx, "Mute", member)

    # ================= UNMUTE =================

    @commands.command()
    async def unmute(self, ctx, member: discord.Member):

        role = discord.utils.get(ctx.guild.roles, name="Muted")

        if role:
            await member.remove_roles(role)

        await ctx.send(f"🔊 {member} unmuted.")
        await self.log(ctx, "Unmute", member)


    # ================= HISTORY =================

    @commands.command()
    async def history(self, ctx, member: discord.Member):

        warns = self.warns.get(str(member.id), [])

        if not warns:
            return await ctx.send("No warnings.")

        text = "\n".join([f"{i+1}. {w}" for i, w in enumerate(warns)])

        embed = discord.Embed(
            title=f"{member}'s Warnings",
            description=text
        )

        await ctx.send(embed=embed)

    # ================= LOCK =================

    @commands.command()
    async def lock(self, ctx):
        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
        await ctx.send("🔒 Channel locked.")

    @commands.command()
    async def unlock(self, ctx):
        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
        await ctx.send("🔓 Channel unlocked.")

    # ================= SLOWMODE =================

    @commands.command()
    async def slowmode(self, ctx, seconds: int):
        await ctx.channel.edit(slowmode_delay=seconds)
        await ctx.send(f"🐢 Slowmode set to {seconds}s")


async def setup(bot):
    await bot.add_cog(Admin(bot))