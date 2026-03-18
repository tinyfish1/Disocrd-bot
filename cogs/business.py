from discord.ext import commands
import discord

from utils.database_functions import (
    get_user_balance,
    update_user_balance,
    get_user_company,
    update_user_company,
    user_has_company,
    get_user_ownership,
    update_user_ownership
)


class Business(commands.Cog):

    def __init__(self, bot):
        self.bot = bot


# ================= COMPANY CHECK =================

    async def require_company(self, ctx):

        user_id = str(ctx.author.id)

        if not user_has_company(user_id):

            await ctx.send(
                "❌ You must create a company first.\n"
                "Use `!startbusiness` to begin."
            )

            return False

        return True


# ================= START BUSINESS =================

    @commands.command()
    async def startbusiness(self, ctx):

        user_id = str(ctx.author.id)

        data = get_user_company(user_id)

        if data["name"]:
            await ctx.send("❌ You already own a company.")
            return

        cost = 50000

        bal, bank = get_user_balance(user_id)

        if bank < cost:
            await ctx.send(
                f"❌ Starting a company costs **${cost:,}**.\n"
                "You don't have enough money."
            )
            return

        update_user_balance(user_id, bal, bank - cost)

        embed = discord.Embed(
            title="🏢 Welcome to Firm Creation",
            description=(
                f"You paid **${cost:,}** to start a company.\n\n"
                "Now choose a company name:\n"
                "`!name <company name>`"
            ),
            color=discord.Color.green()
        )

        await ctx.send(embed=embed)


# ================= NAME COMPANY =================

    @commands.command()
    async def name(self, ctx, *, company):

        user_id = str(ctx.author.id)

        data = get_user_company(user_id)

        if data["name"]:
            await ctx.send("❌ You already own a company.")
            return

        update_user_company(user_id, company, 0)

        await ctx.send(f"🏢 Company created: **{company}**")


# ================= RENAME COMPANY =================

    @commands.command()
    async def renamecompany(self, ctx, *, new_name):

        user_id = str(ctx.author.id)

        data = get_user_company(user_id)

        if not data["name"]:
            await ctx.send("❌ You don't own a company.")
            return

        update_user_company(user_id, new_name, data["display"])

        await ctx.send(f"🏢 Company renamed to **{new_name}**")


# ================= SHOW COMPANY =================

    @commands.command()
    async def mycompany(self, ctx):

        user_id = str(ctx.author.id)

        data = get_user_company(user_id)

        if not data["name"]:
            await ctx.send("❌ No company created.")
            return

        embed = discord.Embed(
            title="🏢 Your Company",
            color=discord.Color.green()
        )

        embed.add_field(name="Name", value=data["name"])

        await ctx.send(embed=embed)


# ================= BUSINESS DATA =================

    businesses = {

        "launderingshop": {
            "name": "Laundering Shop",
            "price": 400000,
            "tax": 0.20
        },

        "gasstation": {
            "name": "Gas Station",
            "price": 1800000,
            "tax": 0.10
        },

        "restaurant": {
            "name": "Restaurant",
            "price": 3000000,
            "tax": 0.03
        }

    }


# ================= BUSINESS MENU =================

    @commands.command()
    async def business(self, ctx):

        if not await self.require_company(ctx):
            return

        embed = discord.Embed(
            title="🏢 Businesses",
            description="Businesses allow you to launder illegal money.",
            color=discord.Color.blue()
        )

        for key, data in self.businesses.items():

            embed.add_field(
                name=data["name"],
                value=(
                    f"Price: **${data['price']:,}**\n"
                    f"Laundering Tax: **{int(data['tax']*100)}%**\n"
                    f"`!buybusiness {key}`"
                ),
                inline=False
            )

        await ctx.send(embed=embed)


# ================= BUY BUSINESS =================

    @commands.command()
    async def buybusiness(self, ctx, business):

        if not await self.require_company(ctx):
            return

        business = business.lower()

        if business not in self.businesses:
            await ctx.send("❌ Invalid business.")
            return

        user_id = str(ctx.author.id)

        ownership = get_user_ownership(user_id)

        if ownership.get(business):
            await ctx.send("❌ You already own this business.")
            return

        price = self.businesses[business]["price"]

        bal, bank = get_user_balance(user_id)

        if bank < price:
            await ctx.send("❌ Not enough money.")
            return

        update_user_balance(user_id, bal, bank - price)

        ownership[business] = True

        update_user_ownership(user_id, ownership)

        await ctx.send(
            f"🏢 You purchased **{self.businesses[business]['name']}**!"
        )


# ================= MY BUSINESSES =================

    @commands.command()
    async def mybusiness(self, ctx):

        if not await self.require_company(ctx):
            return

        user_id = str(ctx.author.id)

        ownership = get_user_ownership(user_id)

        embed = discord.Embed(
            title=f"{ctx.author.name}'s Businesses",
            color=discord.Color.green()
        )

        for key, data in self.businesses.items():

            owned = "✅ Owned" if ownership.get(key) else "❌ Not Owned"

            embed.add_field(
                name=data["name"],
                value=owned,
                inline=False
            )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Business(bot))
