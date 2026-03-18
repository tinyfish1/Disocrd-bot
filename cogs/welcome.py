from discord.ext import commands
import discord

WELCOME_CHANNEL_ID = 1476621114850414704
PLAYER_ROLE_ID = 1471484457268674654


class Welcome(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # ================= MEMBER JOIN =================

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):

        guild = member.guild

        # ================= GIVE ROLE =================
        role = guild.get_role(PLAYER_ROLE_ID)

        if role:
            try:
                await member.add_roles(role)
            except Exception as e:
                print(f"Failed to give role: {e}")

        # ================= SEND WELCOME =================
        channel = guild.get_channel(WELCOME_CHANNEL_ID)

        if not channel:
            return

        embed = discord.Embed(
            title=f"👋 Welcome {member.name}!",
            description=(
                "**Welcome To Unbound SMP!**\n\n"
                "🌌 Step into a world with no limits.\n"
                "Build, explore, and create your own story.\n\n"
                "🔥 Whether you're here to survive, collaborate, or just have fun —\n"
                "**your adventure starts now!**\n\n"
                "⚠ Stay respectful, stay creative, and most importantly...\n"
                "**stay Unbound.**"
            ),
            color=discord.Color.purple()
        )

        embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)

        embed.set_image(url="https://i.imgur.com/4M34hi2.png")  # 🔥 you can change image

        embed.set_footer(text="Welcome to the server!")

        await channel.send(
            content=f"🎉 Welcome {member.mention}!!!",
            embed=embed
        )


async def setup(bot):
    await bot.add_cog(Welcome(bot))