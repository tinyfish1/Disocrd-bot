from discord.ext import commands
import discord
import json
import os

WARN1_ROLE = 1483421888368742411
WARN2_ROLE = 1483422344029671434
PLAYER_ROLE = 1471484457268674654
PRISONER_ROLE = 1483507624384139317

LOG_CHANNEL = 1483507165229617233
JAIL_CHANNEL = 123456789012345678

OWNER_ID = 1070055502714781757
DATA_FILE = "jail_data.json"


class Jail(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.warns = {}
        self.load_data()

    # ================= DATA =================

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            self.save_data()
            return

        with open(DATA_FILE, "r") as f:
            data = json.load(f)

        self.warns = data.get("warns", {})

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump({"warns": self.warns}, f, indent=4)

    # ================= PERMISSION =================

    def is_op(self, ctx):
        admin_cog = self.bot.get_cog("Admin")
        if not admin_cog:
            return False
        return ctx.author.id in admin_cog.op_users or ctx.author.id == OWNER_ID

    def can_punish(self, ctx, member):
        if ctx.author.id == member.id:
            return False
        return ctx.author.top_role > member.top_role

    # ================= LOG =================

    async def send_log(self, ctx, member, reason, warns):

        channel = ctx.guild.get_channel(LOG_CHANNEL)
        if not channel:
            return

        embed = discord.Embed(
            title="⚠ Warning Issued",
            color=discord.Color.orange()
        )

        embed.add_field(name="User", value=f"{member} ({member.id})")
        embed.add_field(name="Warn Count", value=warns)
        embed.add_field(name="Moderator", value=ctx.author.mention)

        if reason:
            embed.add_field(name="Reason", value=reason, inline=False)

        await channel.send(embed=embed)

    # ================= JAIL =================

    async def jail_user(self, ctx, member):

        prisoner = ctx.guild.get_role(PRISONER_ROLE)
        player = ctx.guild.get_role(PLAYER_ROLE)

        if player in member.roles:
            await member.remove_roles(player)

        if prisoner not in member.roles:
            await member.add_roles(prisoner)

        jail_channel = ctx.guild.get_channel(JAIL_CHANNEL)

        if jail_channel:
            await jail_channel.send(f"🚔 {member.mention} has been jailed.")

    async def unjail_user(self, ctx, member):

        prisoner = ctx.guild.get_role(PRISONER_ROLE)
        player = ctx.guild.get_role(PLAYER_ROLE)

        if prisoner in member.roles:
            await member.remove_roles(prisoner)

        if player not in member.roles:
            await member.add_roles(player)

    # ================= WARN =================

    @commands.command()
    async def warn(self, ctx, member: discord.Member, *, reason=None):

        if not self.can_punish(ctx, member):
            return await ctx.send("❌ You cannot warn this user.")

        uid = str(member.id)
        self.warns.setdefault(uid, []).append(reason or "No reason")
        self.save_data()

        warns = len(self.warns[uid])

        warn1 = ctx.guild.get_role(WARN1_ROLE)
        warn2 = ctx.guild.get_role(WARN2_ROLE)

        await member.remove_roles(warn1, warn2)

        if warns == 1:
            await member.add_roles(warn1)

        elif warns == 2:
            await member.add_roles(warn2)

        elif warns >= 3:
            await self.jail_user(ctx, member)
            await ctx.send(f"🚔 {member.mention} jailed (3 warns)")

        await ctx.send(f"⚠ {member.mention} warned ({warns})")
        await self.send_log(ctx, member, reason, warns)

    # ================= JAIL COMMAND =================

    @commands.command()
    async def jail(self, ctx, member: discord.Member):

        if not self.can_punish(ctx, member):
            return await ctx.send("❌ You cannot jail this user.")

        await self.jail_user(ctx, member)
        await ctx.send(f"🚔 {member.mention} jailed.")

    # ================= UNJAIL =================

    @commands.command()
    async def unjail(self, ctx, member: discord.Member):

        await self.unjail_user(ctx, member)
        await ctx.send(f"🔓 {member.mention} released.")

    # ================= PRISON PANEL =================

    @commands.command()
    async def prison(self, ctx):

        if not self.is_op(ctx):
            return

        embed = discord.Embed(
            title="🚔 Prison System",
            color=discord.Color.red()
        )

        embed.add_field(
            name="Commands",
            value="`!jail @user`\n`!unjail @user`",
            inline=False
        )

        embed.add_field(
            name="Auto System",
            value="3 warns = auto jail",
            inline=False
        )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Jail(bot))