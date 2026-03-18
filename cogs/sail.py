
from discord.ext import commands
import discord
import random
from utils.database_functions import get_user_ownership, update_user_balance, get_user_balance


class Sail(commands.Cog):

    def __init__(self, bot):
        self.bot = bot


    @commands.command(name="sail")
    @commands.cooldown(1, 14400, commands.BucketType.user)  # 4 hour cooldown
    async def sail(self, ctx):

        user_id = str(ctx.author.id)

        ownership = get_user_ownership(user_id)

        if not ownership:
            await ctx.send(f"{ctx.author.mention}, you don't own any boats.")
            return

        boats_owned = ownership.get("boats", [])

        # Check if player owns cargo boat
        if "cargoboat" not in boats_owned:
            await ctx.send(
                f"{ctx.author.mention}, you need a **Cargo Boat** to sail cargo."
            )
            return

        earnings = random.randint(4_000_000, 9_000_000)

        balance_data = get_user_balance(user_id)

        if balance_data:
            balance, bank_balance = balance_data
        else:
            balance, bank_balance = 0, 0

        new_balance = balance + earnings

        update_user_balance(user_id, new_balance, bank_balance)

        embed = discord.Embed(
            title="🚢 Cargo Delivery Completed",
            description=(
                f"{ctx.author.mention} sailed cargo across the ocean.\n\n"
                f"💰 Earned: **${earnings:,}**\n"
                f"💵 New Cash Balance: **${new_balance:,}**"
            ),
            color=discord.Color.green()
        )

        embed.set_image(
            url="https://media.istockphoto.com/id/1416040835/photo/aerial-view-of-a-large-loaded-container-cargo-ship-in-motion.jpg?s=612x612&w=0&k=20&c=ZP5DjN5ctgeefdvOBTHhx0h39gSsr2POQ4iw5ZuZRIU="
        )

        embed.set_footer(text="Cargo Shipment")

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Sail(bot))
