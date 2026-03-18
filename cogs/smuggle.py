from discord.ext import commands
import discord
import random

from utils.database_functions import (
    get_user_ownership,
    update_user_balance,
    get_user_balance,
    update_user_ownership
)


class Smuggle(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # ================= SMUGGLE CAR TABLE =================

    smuggle_cars = {
        "toyotac": {
            "name": "Toyota Corolla",
            "chance": 40
        },
        "fordf": {
            "name": "Ford Fusion",
            "chance": 30
        },
        "chevroletm": {
            "name": "Chevrolet Malibu",
            "chance": 20
        },
        "lamborghinih": {
            "name": "Lamborghini Huracan",
            "chance": 7
        },
        "bugattichiron": {
            "name": "Bugatti Chiron",
            "chance": 3
        }
    }

    # ================= SMUGGLE HELP =================

    @commands.command(name="helpsmuggle", aliases=["smugglehelp"])
    async def helpsmuggle(self, ctx):

        embed = discord.Embed(
            title="✈️ Smuggling Guide",
            description="Use planes to smuggle cargo or vehicles.",
            color=discord.Color.blue()
        )

        embed.add_field(
            name="📦 Crate Smuggling",
            value=(
                "`!smuggle`\n"
                "Requirement: **Cessna 172**\n"
                "Reward: **$70,000 – $300,000**\n"
                "Cooldown: **45 minutes**"
            ),
            inline=False
        )

        embed.add_field(
            name="🚗 Car Smuggling",
            value=(
                "`!smuggle car`\n"
                "Requirement: **Cargo Plane (Boeing 787)**\n"
                "Possible Vehicles:\n"
                "• Toyota Corolla\n"
                "• Ford Fusion\n"
                "• Chevrolet Malibu\n"
                "• Lamborghini Huracan\n"
                "• Bugatti Chiron"
            ),
            inline=False
        )

        embed.add_field(
            name="💡 Tip",
            value="Better planes unlock higher value smuggling missions.",
            inline=False
        )

        embed.set_footer(text="Illegal Cargo Operations")

        await ctx.send(embed=embed)

    # ================= SMUGGLE COMMAND =================

    @commands.command(name="smuggle")
    @commands.cooldown(1, 2700, commands.BucketType.user)
    async def smuggle(self, ctx, item: str = None):

        user_id = str(ctx.author.id)

        ownership = get_user_ownership(user_id)

        if not ownership:
            ownership = {}

        planes_owned = ownership.get("planes", [])

        # ================= CAR SMUGGLING =================

        if item == "car":

            if "boeing787" not in planes_owned:

                await ctx.send(
                    f"{ctx.author.mention}, you need a **Cargo Plane (Boeing 787)** to smuggle cars."
                )
                return

            roll = random.randint(1, 100)

            cumulative = 0
            won_car = None

            for car_id, car_data in self.smuggle_cars.items():

                cumulative += car_data["chance"]

                if roll <= cumulative:
                    won_car = car_id
                    break

            if not won_car:
                await ctx.send("❌ Smuggling failed.")
                return

            car_name = self.smuggle_cars[won_car]["name"]

            cars = ownership.get("cars", [])
            cars.append(won_car)

            ownership["cars"] = cars

            update_user_ownership(user_id, ownership)

            embed = discord.Embed(
                title="🚗 Car Smuggled",
                description=f"{ctx.author.mention} successfully smuggled a **{car_name}**!",
                color=discord.Color.green()
            )

            await ctx.send(embed=embed)

        # ================= CRATE SMUGGLING =================

        else:

            if "cessna" not in planes_owned:

                await ctx.send(
                    f"{ctx.author.mention}, you need a **Cessna 172** to smuggle crates."
                )
                return

            earnings = random.randint(70_000, 300_000)

            balance_data = get_user_balance(user_id)

            if balance_data:
                balance, bank_balance = balance_data
            else:
                balance, bank_balance = 0, 0

            new_balance = balance + earnings

            update_user_balance(user_id, new_balance, bank_balance)

            embed = discord.Embed(
                title="✈️ Crates Smuggled",
                description=(
                    f"{ctx.author.mention} smuggled crates using a **Cessna 172**.\n\n"
                    f"💰 Earned: **${earnings:,}**\n"
                    f"💵 New Balance: **${new_balance:,}**"
                ),
                color=discord.Color.green()
            )

            embed.set_image(
                url="https://upload.wikimedia.org/wikipedia/commons/3/3f/Cessna_172_Skyhawk.jpg"
            )

            embed.set_footer(text="Cargo Smuggling")

            await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Smuggle(bot))