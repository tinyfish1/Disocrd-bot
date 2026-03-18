import discord
from discord.ext import commands
import random
import asyncio
import time

from utils.database_functions import (
    get_bank_balance,
    update_bank_balance
)

MAX_BET = 1_000_000
MIN_BET = 1000


# ================= BLACKJACK VIEW =================
class BlackjackView(discord.ui.View):
    def __init__(self, ctx, player, dealer, bet, user_id, balance):
        super().__init__(timeout=30)
        self.ctx = ctx
        self.player = player
        self.dealer = dealer
        self.bet = bet
        self.user_id = user_id
        self.balance = balance
        self.finished = False

    def total(self, hand):
        return sum(hand)

    def draw(self):
        return random.randint(1, 11)

    async def update_embed(self, interaction, reveal_dealer=False):
        embed = discord.Embed(title="🃏 Blackjack")

        dealer_text = (
            f"{self.dealer} ({self.total(self.dealer)})"
            if reveal_dealer else f"[{self.dealer[0]}, ?]"
        )

        embed.description = (
            f"Your hand: {self.player} ({self.total(self.player)})\n"
            f"Dealer: {dealer_text}"
        )

        await interaction.response.edit_message(embed=embed, view=self)

    async def end_game(self, interaction):
        self.finished = True

        while self.total(self.dealer) < 17:
            self.dealer.append(self.draw())

        player_total = self.total(self.player)
        dealer_total = self.total(self.dealer)

        embed = discord.Embed(title="🃏 Blackjack Result")
        embed.description = (
            f"Your: {self.player} ({player_total})\n"
            f"Dealer: {self.dealer} ({dealer_total})"
        )

        if player_total > 21:
            update_bank_balance(self.user_id, self.balance - self.bet)
            embed.add_field(name="Result", value="💀 Bust! You lost.")
        elif dealer_total > 21 or player_total > dealer_total:
            win = int(self.bet * 2)
            update_bank_balance(self.user_id, self.balance + win)
            embed.add_field(name="Result", value=f"🎉 You won {win:,}")
        elif player_total == dealer_total:
            embed.add_field(name="Result", value="⚖️ Draw.")
        else:
            update_bank_balance(self.user_id, self.balance - self.bet)
            embed.add_field(name="Result", value="💀 Dealer wins.")

        self.clear_items()
        await interaction.response.edit_message(embed=embed, view=None)

    @discord.ui.button(label="Hit", style=discord.ButtonStyle.green)
    async def hit(self, interaction: discord.Interaction, button: discord.ui.Button):

        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("Not your game!", ephemeral=True)

        if self.finished:
            return

        self.player.append(self.draw())

        if self.total(self.player) > 21:
            await self.end_game(interaction)
        else:
            await self.update_embed(interaction)

    @discord.ui.button(label="Stand", style=discord.ButtonStyle.red)
    async def stand(self, interaction: discord.Interaction, button: discord.ui.Button):

        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("Not your game!", ephemeral=True)

        if self.finished:
            return

        await self.end_game(interaction)

    async def on_timeout(self):
        if not self.finished:
            self.finished = True


# ================= CASINO COG =================
class Casino(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.cooldowns = {}

    def check_cooldown(self, user_id, seconds):
        now = time.time()
        if user_id in self.cooldowns:
            if now - self.cooldowns[user_id] < seconds:
                return False
        self.cooldowns[user_id] = now
        return True


    # ================= COINFLIP =================
    @commands.command(aliases=["cf"])
    async def coinflip(self, ctx, bet: int, choice: str):

        user_id = str(ctx.author.id)
        balance = get_bank_balance(user_id)

        if not self.check_cooldown(user_id, 5):
            return await ctx.send("⏳ Wait before playing again.")

        choice = choice.lower()

        if choice not in ["heads", "tails"]:
            return await ctx.send("Choose **heads** or **tails**.")

        if bet < MIN_BET or bet > MAX_BET:
            return await ctx.send(f"Bet must be between **{MIN_BET:,}** and **{MAX_BET:,}**.")

        if balance < bet:
            return await ctx.send("❌ Not enough money.")

        embed = discord.Embed(title="🪙 Coinflip", description="Flipping coin...")
        msg = await ctx.send(embed=embed)

        for _ in range(5):
            embed.description = f"Flipping... {random.choice(['Heads','Tails'])}"
            await msg.edit(embed=embed)
            await asyncio.sleep(0.5)

        result = random.choice(["heads", "tails"])

        embed = discord.Embed(title="🪙 Coinflip Result")
        embed.add_field(name="Your Bet", value=choice)
        embed.add_field(name="Result", value=result)

        if result == choice:
            win = int(bet * 1.3)
            update_bank_balance(user_id, balance + win)
            embed.description = f"🎉 Won **{win:,} coins**"
        else:
            update_bank_balance(user_id, balance - bet)
            embed.description = f"💀 Lost **{bet:,} coins**"

        await msg.edit(embed=embed)


    # ================= SLOTS =================
    @commands.command()
    async def slots(self, ctx, bet: int):

        user_id = str(ctx.author.id)
        balance = get_bank_balance(user_id)

        if not self.check_cooldown(user_id, 5):
            return await ctx.send("⏳ Wait before playing again.")

        if bet < MIN_BET or bet > MAX_BET:
            return await ctx.send(f"Bet must be between **{MIN_BET:,}** and **{MAX_BET:,}**.")

        if balance < bet:
            return await ctx.send("❌ Not enough money.")

        symbols = ["🍒", "🍋", "🍊", "💎", "7️⃣"]
        result = [random.choice(symbols) for _ in range(3)]

        embed = discord.Embed(title="🎰 Slots")
        embed.description = " | ".join(result)

        if len(set(result)) == 1:
            win = bet * 3
            update_bank_balance(user_id, balance + win)
            embed.add_field(name="Result", value=f"🔥 JACKPOT! Won {win:,}")
        elif result.count(result[0]) == 2 or result.count(result[1]) == 2:
            win = int(bet * 1.5)
            update_bank_balance(user_id, balance + win)
            embed.add_field(name="Result", value=f"✨ Won {win:,}")
        else:
            update_bank_balance(user_id, balance - bet)
            embed.add_field(name="Result", value=f"💀 Lost {bet:,}")

        await ctx.send(embed=embed)
# ================= CASINO MENU =================

    @commands.command()
    async def casino(self, ctx):

        embed=discord.Embed(
            title="🎰 Casino",
            description=(
                "🎰 `!slots <bet>`\n"
                "🃏 `!blackjack <bet>`\n"
                "🎡 `!roulette <bet> red/black`\n"
                "🪙 `!coinflip <bet> heads/tails`\n"
                "🎲 `!dice <bet>`"
            ),
            color=discord.Color.gold()
        )

        await ctx.send(embed=embed)

    # ================= ROULETTE =================
    @commands.command()
    async def roulette(self, ctx, bet: int, color: str):

        user_id = str(ctx.author.id)
        balance = get_bank_balance(user_id)

        if not self.check_cooldown(user_id, 5):
            return await ctx.send("⏳ Wait before playing again.")

        color = color.lower()

        if color not in ["red", "black", "green"]:
            return await ctx.send("Choose **red**, **black**, or **green**.")

        if bet < MIN_BET or bet > MAX_BET:
            return await ctx.send(f"Bet must be between **{MIN_BET:,}** and **{MAX_BET:,}**.")

        if balance < bet:
            return await ctx.send("❌ Not enough money.")

        result = random.choices(
            ["red", "black", "green"],
            weights=[48, 48, 4]
        )[0]

        embed = discord.Embed(title="🎡 Roulette")
        embed.add_field(name="Your Bet", value=color)
        embed.add_field(name="Result", value=result)

        if result == color:
            win = bet * 14 if color == "green" else bet * 2
            update_bank_balance(user_id, balance + win)
            embed.description = f"🎉 Won **{win:,} coins**"
        else:
            update_bank_balance(user_id, balance - bet)
            embed.description = f"💀 Lost **{bet:,} coins**"

        await ctx.send(embed=embed)


    # ================= SMART BLACKJACK =================
    @commands.command(aliases=["bj"])
    async def blackjack(self, ctx, bet: int):

        user_id = str(ctx.author.id)
        balance = get_bank_balance(user_id)

        if not self.check_cooldown(user_id, 10):
            return await ctx.send("⏳ Wait before playing again.")

        if bet < MIN_BET or bet > MAX_BET:
            return await ctx.send(f"Bet must be between **{MIN_BET:,}** and **{MAX_BET:,}**.")

        if balance < bet:
            return await ctx.send("❌ Not enough money.")

        def draw():
            return random.randint(1, 11)

        player = [draw(), draw()]
        dealer = [draw(), draw()]

        embed = discord.Embed(title="🃏 Blackjack")
        embed.description = (
            f"Your hand: {player} ({sum(player)})\n"
            f"Dealer: [{dealer[0]}, ?]"
        )

        view = BlackjackView(ctx, player, dealer, bet, user_id, balance)

        await ctx.send(embed=embed, view=view)


async def setup(bot):
    await bot.add_cog(Casino(bot))