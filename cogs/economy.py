from discord.ext import commands, tasks
from datetime import datetime, timedelta
import discord
import random

from utils.database_functions import (
    get_user_balance,
    update_user_balance,
    get_last_earning_time,
    update_last_earning_time,
    get_top_users,
    get_user_ownership,
    get_user_job,
    get_word_count
)

GENERAL_CHAT_ID = 1476815673538641981  #owner only channel for now, change later
KINGPIN_ROLE_ID = 1476633051433009214


class Economy(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.treasure_event.start()

    # ================= TREASURE EVENT =================

    @tasks.loop(hours=3)
    async def treasure_event(self):

        await self.bot.wait_until_ready()

        for guild in self.bot.guilds:

            channel = guild.get_channel(GENERAL_CHAT_ID)

            if not channel:
                continue

            treasure_amount = random.randint(20000, 50000)
            claimed = False

            class TreasureView(discord.ui.View):

                def __init__(self):
                    super().__init__(timeout=120)
                    self.message = None

                async def on_timeout(self):
                    if not claimed and self.message:
                        await self.message.edit(view=None)

            view = TreasureView()

            button = discord.ui.Button(
                label="Claim Treasure 💰",
                style=discord.ButtonStyle.green
            )

            async def callback(interaction: discord.Interaction):
                nonlocal claimed

                if claimed:
                    await interaction.response.send_message(
                        "❌ Someone already claimed the treasure!",
                        ephemeral=True
                    )
                    return

                claimed = True

                user_id = str(interaction.user.id)

                balance, bank = get_user_balance(user_id)

                update_user_balance(user_id, balance, bank + treasure_amount)

                button.disabled = True

                await interaction.response.edit_message(view=view)

                await interaction.followup.send(
                    f"🎉 {interaction.user.mention} claimed **${treasure_amount:,}**!"
                )

                view.stop()

            button.callback = callback
            view.add_item(button)

            message = await channel.send(
                f"💰 A treasure worth **${treasure_amount:,}** has appeared!",
                view=view
            )

            view.message = message

    # ================= WITHDRAW =================

    @commands.command(name="withdraw", aliases=["wit", "with"])
    async def withdraw(self, ctx, amount: str):

        user_id = str(ctx.author.id)

        balance, bank = get_user_balance(user_id)

        if amount.lower() == "all":
            amount = bank
        else:
            amount = int(amount)

        if amount > bank:
            return await ctx.send("❌ You don't have that much money in the bank.")

        update_user_balance(user_id, balance + amount, bank - amount)

        await ctx.send(f"{ctx.author.mention} withdrew **${amount:,}**")

    # ================= DEPOSIT =================

    @commands.command(name="deposit", aliases=["dep"])
    async def deposit(self, ctx, amount: str):

        user_id = str(ctx.author.id)

        balance, bank = get_user_balance(user_id)

        if amount.lower() == "all":
            amount = balance
        else:
            amount = int(amount)

        if amount > balance:
            return await ctx.send("❌ You don't have that much cash.")

        update_user_balance(user_id, balance - amount, bank + amount)

        await ctx.send(f"{ctx.author.mention} deposited **${amount:,}**")

    # ================= DAILY =================

    @commands.command(name="daily")
    async def daily(self, ctx):

        user_id = str(ctx.author.id)

        last = get_last_earning_time(user_id)
        now = datetime.now()

        if last and (now - last) < timedelta(days=1):

            next_time = last + timedelta(days=1)

            return await ctx.send(
                f"⏳ Next daily at **{next_time.strftime('%Y-%m-%d %H:%M:%S')}**"
            )

        reward = 10000

        balance, bank = get_user_balance(user_id)

        update_user_balance(user_id, balance + reward, bank)

        update_last_earning_time(user_id, now)

        await ctx.send(
            f"🎁 {ctx.author.mention} claimed **${reward:,}**!"
        )

    # ================= PROFILE =================

    @commands.command(name="balance", aliases=["bal", "profile", "prof"])
    async def balance(self, ctx, member: discord.Member = None):

        if not member:
            member = ctx.author

        user_id = str(member.id)

        balance, bank_balance = get_user_balance(user_id)

        ownership = get_user_ownership(user_id)

        diploma = "✅" if ownership.get("diploma") else "❌"
        apartment = "✅" if ownership.get("apartment") else "❌"
        autoshop = "✅" if ownership.get("autoshop") else "❌"

        job = get_user_job(user_id)
        words = get_word_count(user_id)

        embed = discord.Embed(
            title=f"{member.display_name}'s Profile",
            color=discord.Color.green()
        )

        embed.add_field(name="💵 Cash", value=f"${balance:,}", inline=True)
        embed.add_field(name="🏦 Bank", value=f"${bank_balance:,}", inline=True)

        embed.add_field(name="💼 Job", value=job, inline=False)

        embed.add_field(
            name="🏢 Properties",
            value=f"Apartment: {apartment}\nAutoshop: {autoshop}",
            inline=False
        )

        embed.add_field(name="🎓 Diploma", value=diploma, inline=False)

        embed.set_thumbnail(url=member.display_avatar.url)

        await ctx.send(embed=embed)

    # ================= LEADERBOARD =================

    @commands.command(name="leaderboard", aliases=["leader", "rich", "top"])
    async def leaderboard(self, ctx):

        top_users = get_top_users(limit=10)
        top_users = [u for u in top_users if int(u[0]) != ctx.author.id][:10]

        embed = discord.Embed(
            title="🏆 Richest Players",
            description="Top 10 wealthiest players",
            color=discord.Color.gold()
        )

        medals = ["👑", "🥈", "🥉"]

        guild = ctx.guild
        kingpin_role = guild.get_role(KINGPIN_ROLE_ID)

        kingpin_member = None

        for position, user in enumerate(top_users, start=1):

            member = await self.bot.fetch_user(int(user[0]))
            total = user[1] + user[2]

            if position == 1:
                kingpin_member = guild.get_member(member.id)

            prefix = medals[position - 1] if position <= 3 else f"#{position}"

            embed.add_field(
                name=f"{prefix} • {member.display_name}",
                value=f"💰 ${total:,}",
                inline=False
            )

        if kingpin_member and kingpin_role:

            for m in guild.members:
                if kingpin_role in m.roles and m != kingpin_member:
                    await m.remove_roles(kingpin_role)

            if kingpin_role not in kingpin_member.roles:
                await kingpin_member.add_roles(kingpin_role)

        await ctx.send(embed=embed)

    # ================= PAY =================

    @commands.command(name="pay", aliases=["send"])
    async def pay(self, ctx, member: discord.Member, amount: int):

        sender_id = str(ctx.author.id)
        target_id = str(member.id)

        balance, bank = get_user_balance(sender_id)

        if amount > bank:
            return await ctx.send("❌ Not enough money in your bank.")

        update_user_balance(sender_id, balance, bank - amount)

        t_balance, t_bank = get_user_balance(target_id)

        update_user_balance(target_id, t_balance, t_bank + amount)

        await ctx.send(
            f"💸 {ctx.author.mention} paid {member.mention} **${amount:,}**"
        )


async def setup(bot):
    await bot.add_cog(Economy(bot))