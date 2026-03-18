from discord.ext import commands
import discord

APPLICATION_CATEGORY_ID = 1483534234869174302
STAFF_ROLE_ID = 1480932561449648230


# ================= REVIEW BUTTONS =================

class ReviewView(discord.ui.View):
    def __init__(self, user: discord.Member):
        super().__init__(timeout=None)
        self.user = user

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.green)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):

        await interaction.response.send_message("✅ Application accepted.", ephemeral=True)

        await interaction.channel.send(f"🎉 {self.user.mention} has been accepted!")

    @discord.ui.button(label="Deny", style=discord.ButtonStyle.red)
    async def deny(self, interaction: discord.Interaction, button: discord.ui.Button):

        await interaction.response.send_message("❌ Application denied.", ephemeral=True)

        await interaction.channel.send(f"❌ {self.user.mention} has been denied.")


# ================= START BUTTON =================

class ApplyView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(label="Start Application", style=discord.ButtonStyle.blurple, emoji="📄")
    async def apply(self, interaction: discord.Interaction, button: discord.ui.Button):

        await interaction.response.send_message(
            "📩 Check your DMs to continue the application.",
            ephemeral=True
        )

        user = interaction.user

        questions = [
            "What is your age?",
            "Why do you want to be staff?",
            "Do you have experience?",
            "How active are you daily?",
            "Why should we choose you?"
        ]

        answers = []

        try:
            await user.send("📋 **Staff Application Started**")

            for q in questions:
                await user.send(f"**{q}**")

                def check(m):
                    return m.author == user and isinstance(m.channel, discord.DMChannel)

                msg = await self.bot.wait_for("message", check=check, timeout=120)
                answers.append(msg.content)

        except:
            return await user.send("❌ Application cancelled (timeout).")

        guild = interaction.guild
        category = guild.get_channel(APPLICATION_CATEGORY_ID)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True),
            guild.get_role(STAFF_ROLE_ID): discord.PermissionOverwrite(view_channel=True)
        }

        channel = await guild.create_text_channel(
            name=f"application-{user.id}",
            category=category,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title="📋 New Staff Application",
            color=discord.Color.blue()
        )

        for i, (q, a) in enumerate(zip(questions, answers), start=1):
            embed.add_field(name=f"Q{i}: {q}", value=a, inline=False)

        await channel.send(
            content=f"{user.mention} <@&{STAFF_ROLE_ID}>",
            embed=embed,
            view=ReviewView(user)
        )

        await user.send("✅ Application submitted successfully!")


# ================= COG =================

class StaffApplication(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def applypanel(self, ctx):

        embed = discord.Embed(
            title="📋 Staff Applications",
            description=(
                "**Staff Application Rules**\n"
                "1. Minimum age 16+\n"
                "2. Be respectful\n"
                "3. Be active\n"
                "4. Follow rules\n"
                "5. No abuse of power\n"
                "6. Help members\n"
                "7. Work with staff\n"
                "8. No toxicity\n"
                "9. Listen to admins\n"
                "10. Stay active\n\n"
                "Click below to apply 👇"
            ),
            color=discord.Color.blurple()
        )

        await ctx.send(embed=embed, view=ApplyView(self.bot))


async def setup(bot):
    await bot.add_cog(StaffApplication(bot))