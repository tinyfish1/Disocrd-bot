from discord.ext import commands, tasks
import discord

from utils.database_functions import (
    get_all_users,
    get_user_balance,
    update_user_balance
)

OWNER_ID = 1070055502714781757
TAX_PERCENT = 0.02


class Tax(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.tax_loop = self.tax_task

    # ================= TAX LOOP =================

    @tasks.loop(hours=2)
    async def tax_task(self):

        await self.bot.wait_until_ready()

        total_collected = 0
        users_taxed = 0

        users = get_all_users()

        for user_id in users:

            try:
                balance, bank = get_user_balance(str(user_id))

                total_money = balance + bank

                if total_money <= 0:
                    continue

                tax = int(total_money * TAX_PERCENT)

                if tax <= 0:
                    continue

                # take from bank first
                if bank >= tax:
                    bank -= tax
                else:
                    remaining = tax - bank
                    bank = 0
                    balance = max(0, balance - remaining)

                update_user_balance(str(user_id), balance, bank)

                total_collected += tax
                users_taxed += 1

            except Exception as e:
                print(f"Tax error for {user_id}: {e}")

        print(f"[TAX] Collected ${total_collected} from {users_taxed} users")

    # ================= START TAX =================

    @commands.command()
    async def tax(self, ctx):

        if ctx.author.id != OWNER_ID:
            return

        if self.tax_task.is_running():
            return await ctx.send("❌ Tax system is already running.")

        self.tax_task.start()

        await ctx.send("💸 Tax system started (2% every 2 hours).")

    # ================= STOP TAX =================

    @commands.command()
    async def stoptax(self, ctx):

        if ctx.author.id != OWNER_ID:
            return

        if not self.tax_task.is_running():
            return await ctx.send("❌ Tax system is not running.")

        self.tax_task.cancel()

        await ctx.send("🛑 Tax system stopped.")


async def setup(bot):
    await bot.add_cog(Tax(bot))