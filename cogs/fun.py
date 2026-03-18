import discord
from discord.ext import commands
from discord.ui import Button, View
from utils.database_functions import get_bank_balance, update_bank_balance 
from datetime import timedelta
import random
import asyncio

KINGPIN_ROLE = 1476633051433009214
OG_ROLE = 1476633629852569794

# ================= GIFS =================

KISS_GIFS = [
    "https://media.giphy.com/media/G3va31oEEnIkM/giphy.gif",
    "https://media.giphy.com/media/FqBTvSNjNzeZG/giphy.gif"
]

MARRY_GIFS = [
    "https://media.giphy.com/media/vTfFCC3rSfKco/giphy.gif",
    "https://media.giphy.com/media/UJG50B8TJD5Mk/giphy.gif"
]

KILL_GIFS = [
    "https://media.giphy.com/media/7rlOpaiJoUgRI5pKoZ/giphy.gif",
    "https://media.giphy.com/media/m9qFlZsYUmEU7iX7El/giphy.gif"
]

ORBIT_GIFS = [
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExbmUxejd0dXRhN3NiYzA0N3puOGcxYmI0cXo1bm1wazBhOHAyYTIwNCZlcD12MV9naWZzX3NlYXJjaCZjdD1n/l2JJOhaiTmwJSYaVG/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExbmUxejd0dXRhN3NiYzA0N3puOGcxYmI0cXo1bm1wazBhOHAyYTIwNCZlcD12MV9naWZzX3NlYXJjaCZjdD1n/3ohs85iqeJ8qG6C2Hu/giphy.gif"
]

BOMB_GIFS = [
    "https://media.giphy.com/media/oe33xf3B50fsc/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExZjJiZW9nNWpjM2xuZGRjajVscXdveXI3eGk1ZWFmYXlhZHN5NDZxZiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/KzKXmxsMue4CSxzYBK/giphy.gif"
]


# ================= KMK VIEW =================

class KMKView(View):

    def __init__(self, target):
        super().__init__(timeout=60)
        self.target = target

    @discord.ui.button(label="Kiss", emoji="💋", style=discord.ButtonStyle.success)
    async def kiss(self, interaction: discord.Interaction, button: Button):

        gif = random.choice(KISS_GIFS)

        embed = discord.Embed(
            description=f"{interaction.user.mention} kissed {self.target.mention} 💋",
            color=discord.Color.pink()
        )

        embed.set_image(url=gif)
        await interaction.response.send_message(embed=embed)
        

    @discord.ui.button(label="Marry", emoji="💍", style=discord.ButtonStyle.primary)
    async def marry(self, interaction: discord.Interaction, button: Button):

        gif = random.choice(MARRY_GIFS)

        embed = discord.Embed(
            description=f"{interaction.user.mention} married {self.target.mention} 💍",
            color=discord.Color.gold()
        )

        embed.set_image(url=gif)
        await interaction.response.send_message(embed=embed)

    @discord.ui.button(label="Kill", emoji="🔫", style=discord.ButtonStyle.danger)
    async def kill(self, interaction: discord.Interaction, button: Button):

        gif = random.choice(KILL_GIFS)

        embed = discord.Embed(
            description=f"{interaction.user.mention} sniped {self.target.mention} 🔫",
            color=discord.Color.red()
        )

        embed.set_image(url=gif)
        await interaction.response.send_message(embed=embed)


# ================= FUN COG =================

class Fun(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

# ================= KMK =================

    @commands.command()
    async def kmk(self, ctx, member: discord.Member):

        embed = discord.Embed(
            title="💋 Kiss • 💍 Marry • 🔫 Kill",
            description=f"What will you do with {member.mention}?"
        )

        await ctx.send(embed=embed, view=KMKView(member))


# ================= ROB =================

    @commands.command(name="rob", aliases=["steal"])
    @commands.cooldown(1,5,commands.BucketType.user)
    async def rob(self, ctx, member: discord.Member):

        if member == ctx.author:
            return await ctx.send("❌ You cannot rob yourself.")

        if member.bot:
            return await ctx.send("❌ Invalid target.")

        user_id = str(ctx.author.id)
        target_id = str(member.id)

        target_balance = get_bank_balance(target_id)

        if target_balance <= 0:
            return await ctx.send("They have no money.")

        steal = min(random.randint(1000,4000), target_balance)

        update_bank_balance(user_id, get_bank_balance(user_id) + steal)
        update_bank_balance(target_id, target_balance - steal)

        await ctx.send(f"💰 {ctx.author.mention} stole **{steal:,} coins** from {member.mention}")

    @rob.error
    async def rob_error(self, ctx, error):

        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                f"⏳ {ctx.author.mention} wait **{round(error.retry_after,1)}s** before robbing again."
            )


# ================= BOMB =================

    @commands.command()
    @commands.cooldown(1,60,commands.BucketType.user)
    async def bomb(self, ctx, member: discord.Member):

        if member.bot or member == ctx.author:
            return await ctx.send("Invalid target.")

        cost = 50000
        user_id = str(ctx.author.id)

        balance = get_bank_balance(user_id)

        if balance < cost:
            return await ctx.send("❌ Need **50,000 coins**.")

        update_bank_balance(user_id, balance - cost)

        try:
            await member.timeout(timedelta(seconds=15))
        except:
            return await ctx.send("❌ Cannot timeout user.")

        gif = random.choice(BOMB_GIFS)

        embed = discord.Embed(
            title="💣 Bomb Detonated!",
            description=(
                f"{ctx.author.mention} bombed {member.mention}\n\n"
                f"🔇 {member.mention} has been **muted for 15 seconds**"
            ),
            color=discord.Color.orange()
        )

        embed.set_image(url=gif)

        await ctx.send(embed=embed)

    @bomb.error
    async def bomb_error(self, ctx, error):

        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                f"⏳ {ctx.author.mention} wait **{round(error.retry_after)} seconds** before using **bomb** again."
            )


# ================= ORBIT =================

    @commands.command()
    @commands.cooldown(1,120,commands.BucketType.user)
    async def orbit(self, ctx, member: discord.Member):

        if member.bot or member == ctx.author:
            return await ctx.send("Invalid target.")

        cost = 100000
        user_id = str(ctx.author.id)

        balance = get_bank_balance(user_id)

        if balance < cost:
            return await ctx.send("❌ Need **100,000 coins**.")

        update_bank_balance(user_id, balance - cost)

        try:
            await member.timeout(timedelta(seconds=30))
        except:
            return await ctx.send("❌ Cannot timeout user.")

        gif = random.choice(ORBIT_GIFS)

        embed = discord.Embed(
            title="🛰 Orbital Strike!",
            description=(
                f"{ctx.author.mention} launched an orbital strike on {member.mention}\n\n"
                f"🔇 {member.mention} has been **muted for 30 seconds**"
            ),
            color=discord.Color.red()
        )

        embed.set_image(url=gif)

        await ctx.send(embed=embed)

    @orbit.error
    async def orbit_error(self, ctx, error):

        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                f"⏳ {ctx.author.mention} wait **{round(error.retry_after)} seconds** before using **orbit** again."
            )

async def setup(bot):
    await bot.add_cog(Fun(bot))