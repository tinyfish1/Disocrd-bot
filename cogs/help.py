import discord
from discord.ext import commands


# ================= HELP VIEW =================

class HelpView(discord.ui.View):

    def __init__(self, author):
        super().__init__(timeout=120)
        self.author = author
        self.page = 0
        self.pages = self.create_pages()

    # ================= CREATE PAGES =================

    def create_pages(self):

        pages = []

        # PAGE 1 — FUN / ECONOMY / SHOP
        embed = discord.Embed(
            title="📘 Help • Fun / Economy / Shop",
            color=discord.Color.green()
        )

        embed.add_field(
            name="🎮 Fun",
            value=(
                "`!orbit @user`\n"
                "`!bomb @user`\n"
                "`!rob @user`\n"
                "`!kmk @user`"
            ),
            inline=False
        )

        embed.add_field(
            name="💰 Economy",
            value=(
                "`!bal` / `!balance`\n"
                "`!deposit <amount>`\n"
                "`!withdraw <amount>`\n"
                "`!daily`\n"
                "`!leaderboard`"
            ),
            inline=False
        )

        embed.add_field(
            name="🛒 Shop",
            value=(
                "`!shop`\n"
                "`!purchase`\n"
                "`!garage`\n"
                "`!harbor`\n"
                "`!hangar`"
            ),
            inline=False
        )

        pages.append(embed)

        # PAGE 2 — JOBS / HEISTS / CONTRACTS
        embed = discord.Embed(
            title="💼 Help • Jobs / Heists / Contracts",
            color=discord.Color.green()
        )

        embed.add_field(
            name="💼 Jobs",
            value=(
                "`!jobs`\n"
                "`!work <job>`\n"
                "`!shift`"
            ),
            inline=False
        )

        embed.add_field(
            name="💎 Heists",
            value=(
                "`!heists`\n"
                "`!fleeca @user`\n"
                "`!setup guns/getaway/gear`\n"
                "`!start <heist>`"
            ),
            inline=False
        )

        embed.add_field(
            name="📜 Contracts",
            value=(
                "`!contracts`\n"
                "`!purchase item autoshop`\n"
                "`!uniondep`\n"
                "`!drdre`"
            ),
            inline=False
        )

        pages.append(embed)

        # PAGE 3 — COMPANY / BUSINESS
        embed = discord.Embed(
            title="🏢 Help • Company & Business",
            color=discord.Color.green()
        )

        embed.add_field(
            name="🏢 Company",
            value=(
                "`!startbusiness`\n"
                "`!name <company>`\n"
                "`!renamecompany <name>`\n"
                "`!mycompany`"
            ),
            inline=False
        )

        embed.add_field(
            name="📦 Business",
            value=(
                "`!business`\n"
                "`!buybusiness <name>`\n"
                "`!mybusiness`"
            ),
            inline=False
        )

        pages.append(embed)

        return pages

    # ================= BUTTON CHECK =================

    async def interaction_check(self, interaction: discord.Interaction):

        if interaction.user != self.author:

            await interaction.response.send_message(
                "❌ You can't control someone else's help menu.",
                ephemeral=True
            )

            return False

        return True

    # ================= PREVIOUS BUTTON =================

    @discord.ui.button(label="⬅ Previous", style=discord.ButtonStyle.gray)
    async def previous(self, interaction: discord.Interaction, button: discord.ui.Button):

        if self.page > 0:
            self.page -= 1

        await interaction.response.edit_message(
            embed=self.pages[self.page],
            view=self
        )

    # ================= NEXT BUTTON =================

    @discord.ui.button(label="Next ➡", style=discord.ButtonStyle.green)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button):

        if self.page < len(self.pages) - 1:
            self.page += 1

        await interaction.response.edit_message(
            embed=self.pages[self.page],
            view=self
        )


# ================= HELP COG =================

class Help(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help")
    async def help_command(self, ctx):

        view = HelpView(ctx.author)

        embed = view.pages[0]

        embed.set_footer(text="Page 1 / 3")

        await ctx.send(embed=embed, view=view)


async def setup(bot):
    await bot.add_cog(Help(bot))
