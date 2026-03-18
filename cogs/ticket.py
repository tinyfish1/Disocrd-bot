from discord.ext import commands
import discord

TICKET_CATEGORY_ID = 1480985652853215232
SUPPORT_ROLE_ID = 1479713830392299763


# ================= CLOSE BUTTON =================

class CloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Close Ticket",
        style=discord.ButtonStyle.red,
        emoji="🔒"
    )
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("🔒 Closing...", ephemeral=True)
        await interaction.channel.delete()


# ================= DROPDOWN =================

class TicketSelect(discord.ui.Select):
    def __init__(self):

        options = [
            discord.SelectOption(label="Support", emoji="🛠"),
            discord.SelectOption(label="Report", emoji="🚨"),
            discord.SelectOption(label="Question", emoji="❓"),
        ]

        super().__init__(
            placeholder="Select ticket type...",
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild
        user = interaction.user

        category = guild.get_channel(TICKET_CATEGORY_ID)
        support_role = guild.get_role(SUPPORT_ROLE_ID)

        if not category:
            return await interaction.followup.send("❌ Category not found.", ephemeral=True)

        if not support_role:
            return await interaction.followup.send("❌ Support role not found.", ephemeral=True)

        ticket_type = self.values[0].lower()

        # prevent duplicates
        for ch in category.channels:
            if ch.name == f"{ticket_type}-{user.id}":
                return await interaction.followup.send(
                    "❌ You already have a ticket.",
                    ephemeral=True
                )

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True),
            support_role: discord.PermissionOverwrite(view_channel=True)
        }

        channel = await guild.create_text_channel(
            name=f"{ticket_type}-{user.id}",
            category=category,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title=f"🎫 {ticket_type.title()} Ticket",
            description="Explain your issue clearly.",
            color=discord.Color.green()
        )

        await channel.send(
            content=f"{user.mention} {support_role.mention}",
            embed=embed,
            view=CloseView()
        )

        await interaction.followup.send(f"✅ {channel.mention}", ephemeral=True)


# ================= VIEW =================

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)  # no persistence needed
        self.add_item(TicketSelect())


# ================= COG =================

class Ticket(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def ticket(self, ctx):

        # 🔥 CLEAR CHANNEL
        try:
            await ctx.channel.purge(limit=100)
        except:
            pass

        # 🔥 SEND PANEL
        embed = discord.Embed(
            title="🎫 Create a Ticket",
            description=(
                "1. Create a ticket only for important issues.\n"
                "2. Do not spam tickets.\n"
                "3. Explain your issue clearly.\n"
                "4. Respect staff.\n"
                "5. Wait patiently.\n\n"
                "Select a type below 👇"
            ),
            color=discord.Color.blurple()
        )

        await ctx.send(embed=embed, view=TicketView())


async def setup(bot):
    await bot.add_cog(Ticket(bot))