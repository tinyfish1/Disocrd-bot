
import discord
from discord.ext import commands
from utils.database_functions import (
    get_user_balance,
    update_user_balance,
    get_user_ownership
)
import time


class Contracts(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.contract_cooldowns = {}

    contract_rewards = {
        "gernald": 250000,
        "uniondep": 250000,
        "drdre": 400000,
        "lamar": 250000,
        "frank": 250000,
        "rescue": 250000
    }

    contract_images = {
        "gernald": "https://static.wikia.nocookie.net/gtawiki/images/3/30/Gerald-GTAO.png",
        "uniondep": "https://static.wikia.nocookie.net/gtawiki/images/5/5a/UnionDepository-GTAO.png",
        "drdre": "https://static.wikia.nocookie.net/gtawiki/images/0/05/TheContract-GTAO.png",
        "lamar": "https://static.wikia.nocookie.net/gtawiki/images/8/8f/LamarDavis-GTAO.png",
        "frank": "https://static.wikia.nocookie.net/gtawiki/images/d/d2/FranklinClinton-GTAO.png",
        "rescue": "https://static.wikia.nocookie.net/gtawiki/images/2/2f/RescueOperation-GTAO.png"
    }


    # ===== CONTRACT CORE =====

    async def perform_contract(self, ctx, contract_name):

        user_id = str(ctx.author.id)
        ownership = get_user_ownership(user_id)

        if not ownership or not ownership.get("autoshop", False):
            await ctx.send(
                f"{ctx.author.mention}, you need an **Autoshop** to do contracts.\n"
                f"Buy one using **!purchase item autoshop**."
            )
            return

        now = time.time()

        if user_id in self.contract_cooldowns:

            last_time = self.contract_cooldowns[user_id]
            time_left = 3600 - (now - last_time)

            if time_left > 0:

                minutes = int(time_left // 60)
                seconds = int(time_left % 60)

                await ctx.send(
                    f"{ctx.author.mention}, wait **{minutes}m {seconds}s** before another contract."
                )
                return

        balance, bank = get_user_balance(user_id)

        reward = self.contract_rewards[contract_name]

        new_bank = bank + reward

        update_user_balance(user_id, balance, new_bank)

        self.contract_cooldowns[user_id] = now

        embed = discord.Embed(
            title=f"Contract Completed: {contract_name.title()}",
            description=f"{ctx.author.mention} earned **${reward:,}**",
            color=discord.Color.green()
        )

        embed.add_field(
            name="Payment",
            value=f"${reward:,} deposited to your bank.",
            inline=False
        )

        embed.set_image(url=self.contract_images[contract_name])

        await ctx.send(embed=embed)


    # ===== CONTRACT LIST =====

    @commands.command(name="contracts",aliases=["contract"])
    async def contracts(self, ctx):

        user_id = str(ctx.author.id)
        ownership = get_user_ownership(user_id)

        if not ownership or not ownership.get("autoshop", False):

            await ctx.send(
                f"{ctx.author.mention}, you need an **Autoshop** to access contracts.\n"
                f"Buy one using **!purchase item autoshop**."
            )
            return

        embed = discord.Embed(
            title="Available Contracts",
            description="Complete contracts to earn money.",
            color=discord.Color.green()
        )

        embed.add_field(name="General Contract", value="`!gernald` - $250,000", inline=False)
        embed.add_field(name="Union Depository", value="`!uniondep` - $250,000", inline=False)
        embed.add_field(name="Dr Dre Contract", value="`!drdre` - $400,000", inline=False)
        embed.add_field(name="Lamar Contract", value="`!lamar` - $250,000", inline=False)
        embed.add_field(name="Franklin Contract", value="`!frank` - $250,000", inline=False)
        embed.add_field(name="Rescue Operation", value="`!rescue` - $250,000", inline=False)

        await ctx.send(embed=embed)


    # ===== CONTRACT COMMANDS =====

    @commands.command()
    async def gernald(self, ctx):
        await self.perform_contract(ctx, "gernald")

    @commands.command()
    async def uniondep(self, ctx):
        await self.perform_contract(ctx, "uniondep")

    @commands.command()
    async def drdre(self, ctx):
        await self.perform_contract(ctx, "drdre")

    @commands.command()
    async def lamar(self, ctx):
        await self.perform_contract(ctx, "lamar")

    @commands.command()
    async def frank(self, ctx):
        await self.perform_contract(ctx, "frank")

    @commands.command()
    async def rescue(self, ctx):
        await self.perform_contract(ctx, "rescue")


async def setup(bot):
    await bot.add_cog(Contracts(bot))
