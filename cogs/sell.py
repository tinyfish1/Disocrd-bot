from discord.ext import commands
import discord
import random
import time

from utils.database_functions import (
    get_user_ownership,
    update_user_balance,
    get_user_balance,
    update_user_ownership
)


class Sell(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.drug_cooldowns = {}
        self.goods_cooldowns = {}

    car_prices = {
        "hondac": 25000,
        "toyotac": 30000,
        "fordf": 35000,
        "chevroletm": 28000,
        "ferrarif8": 3000000,
        "lamborghinih": 2500000,
        "porsche911": 2000000,
        "mclaren720s": 2200000,
        "astonmartindbs": 2800000,
        "bugattichiron": 5000000,
        "koenigseggjesko": 6500000
    }

    boat_prices = {
        "luxuryyacht": 10000000,
        "speedboat": 500000,
        "sailboat": 750000,
        "kosatka": 25000000,
        "cargoboat": 100000000
    }

    air_prices = {
        "cessna": 100000,
        "gulfstream": 65000000,
        "boeing787": 250000000,
        "piper": 120000,
        "cirrus": 500000
    }

    @commands.command(name="sell")
    async def sell(self, ctx, category: str, item: str = None):

        user_id = str(ctx.author.id)
        category = category.lower()

        ownership = get_user_ownership(user_id)
        balance, bank_balance = get_user_balance(user_id)

        # ================= SELL GOODS =================

        if category == "goods":

            cooldown = 600  # 10 minutes
            now = time.time()

            if user_id in self.goods_cooldowns:

                elapsed = now - self.goods_cooldowns[user_id]

                if elapsed < cooldown:

                    remaining = cooldown - elapsed
                    m = int(remaining // 60)
                    s = int(remaining % 60)

                    await ctx.send(
                        f"⏳ Wait **{m}m {s}s** before selling goods again."
                    )
                    return

            cars_owned = ownership.get("cars", [])

            if "toyotac" not in cars_owned:
                await ctx.send(
                    f"{ctx.author.mention}, you need a **Toyota Corolla** to sell goods."
                )
                return

            earnings = random.randint(1000, 1500)

            update_user_balance(user_id, balance + earnings, bank_balance)

            self.goods_cooldowns[user_id] = now

            embed = discord.Embed(
                title="📦 Goods Sold",
                description=f"{ctx.author.mention} delivered goods.\n\n💰 Earned **${earnings:,}**",
                color=discord.Color.green()
            )

            await ctx.send(embed=embed)

        # ================= DRUG SALES =================

        elif category in ["cocaine", "meth", "weed", "heroin"]:

            cooldown = 600  # 10 minutes
            now = time.time()

            key = (user_id, category)

            if key in self.drug_cooldowns:

                elapsed = now - self.drug_cooldowns[key]

                if elapsed < cooldown:

                    remaining = cooldown - elapsed
                    m = int(remaining // 60)
                    s = int(remaining % 60)

                    await ctx.send(
                        f"⏳ Wait **{m}m {s}s** before selling **{category}** again."
                    )
                    return

            earnings_range = {
                "cocaine": (20000, 30000),
                "meth": (15000, 25000),
                "weed": (5000, 15000),
                "heroin": (20000, 30000)
            }

            earnings = random.randint(*earnings_range[category])

            update_user_balance(user_id, balance + earnings, bank_balance)

            self.drug_cooldowns[key] = now

            embed = discord.Embed(
                title=f"💊 {category.capitalize()} Sold",
                description=f"{ctx.author.mention} sold **{category}**.\n\n💰 Earned **${earnings:,}**",
                color=discord.Color.green()
            )

            await ctx.send(embed=embed)

        # ================= SELL CAR =================

        elif category == "car":

            cars = ownership.get("cars", [])

            if item not in cars:
                await ctx.send("❌ You don't own that car.")
                return

            if item not in self.car_prices:
                await ctx.send("❌ Invalid car.")
                return

            sell_price = int(self.car_prices[item] * 0.7)

            cars.remove(item)
            ownership["cars"] = cars
            update_user_ownership(user_id, ownership)

            update_user_balance(user_id, balance + sell_price, bank_balance)

            await ctx.send(
                f"🚗 {ctx.author.mention} sold **{item}** for **${sell_price:,}**"
            )

        # ================= SELL BOAT =================

        elif category == "boat":

            boats = ownership.get("boats", [])

            if item not in boats:
                await ctx.send("❌ You don't own that boat.")
                return

            if item not in self.boat_prices:
                await ctx.send("❌ Invalid boat.")
                return

            sell_price = int(self.boat_prices[item] * 0.7)

            boats.remove(item)
            ownership["boats"] = boats
            update_user_ownership(user_id, ownership)

            update_user_balance(user_id, balance + sell_price, bank_balance)

            await ctx.send(
                f"🚤 {ctx.author.mention} sold **{item}** for **${sell_price:,}**"
            )

        # ================= SELL AIRCRAFT =================

        elif category == "air":

            planes = ownership.get("planes", [])

            if item not in planes:
                await ctx.send("❌ You don't own that aircraft.")
                return

            if item not in self.air_prices:
                await ctx.send("❌ Invalid aircraft.")
                return

            sell_price = int(self.air_prices[item] * 0.7)

            planes.remove(item)
            ownership["planes"] = planes
            update_user_ownership(user_id, ownership)

            update_user_balance(user_id, balance + sell_price, bank_balance)

            await ctx.send(
                f"✈️ {ctx.author.mention} sold **{item}** for **${sell_price:,}**"
            )

        else:
            await ctx.send("❌ Invalid sell category.")


async def setup(bot):
    await bot.add_cog(Sell(bot))