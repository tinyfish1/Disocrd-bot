from discord.ext import commands
import discord
import random
import asyncio
import time

from utils.database_functions import (
    get_user_balance,
    update_user_balance
)


class Heists(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.active_heists = {}
        self.setups = {}
        self.cooldowns = {}
        self.running_heists = set()

    # ================= HEIST DATA =================

    heist_rewards = {
        "fleeca": 120000,
        "prisonbreak": 200000,
        "humanelabs": 1500000,
        "seriesa": 883750,
        "datab": 1200000,
        "bogdan": 1800000,
        "doomsday": 2800000,
        "bigscore": 300000,
        "cayoperico": 1200000
    }

    heist_crew_limits = {
        "fleeca": (1, 1),
        "prisonbreak": (3, 3),
        "humanelabs": (3, 3),
        "seriesa": (3, 3),
        "datab": (3, 3),
        "bogdan": (3, 3),
        "doomsday": (3, 3),
        "bigscore": (1, 3),
        "cayoperico": (1, 3)
    }

    heist_images = {
        "fleeca": "https://static.wikia.nocookie.net/gtawiki/images/5/5b/FleecaJob-GTAO.png",
        "prisonbreak": "https://static.wikia.nocookie.net/gtawiki/images/9/91/PrisonBreak-GTAO.png",
        "humanelabs": "https://static.wikia.nocookie.net/gtawiki/images/1/15/HumaneRaid-JobImage-GTAO.jpg",
        "seriesa": "https://static.wikia.nocookie.net/gtawiki/images/5/5e/SeriesA-GTAO.png",
        "datab": "https://static.wikia.nocookie.net/gtawiki/images/2/2e/TheDataBreaches-GTAO-JobImage.jpg",
        "bogdan": "https://www.gtabase.com/images/jch-optimize/ng/images_gta-5_online-jobs_heists_doomsday-heist-2.webp",
        "doomsday": "https://static.wikia.nocookie.net/gtawiki/images/b/bd/TheHeistChallenge2024Week2-GTAOe-Header.jpg",
        "bigscore": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQk5kl6w_ZxcRr4txU5vOUH2TVFjnpAUNqdBg&s",
        "cayoperico": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcThLGcFsOfFOAjDPSW3Hbl9BIY5LgJd3UkNAw&s"
    }

    cooldown_time = 3600

    # ================= START HEIST =================

    async def start_heist(self, ctx, heist_name, members):

        user_id = ctx.author.id
        heist_name = heist_name.lower()

        cooldown_key = (user_id, heist_name)

        if cooldown_key in self.cooldowns:

            elapsed = time.time() - self.cooldowns[cooldown_key]

            if elapsed < self.cooldown_time:

                remaining = self.cooldown_time - elapsed
                minutes = int(remaining // 60)
                seconds = int(remaining % 60)

                await ctx.send(
                    f"⏳ Wait **{minutes}m {seconds}s** before starting **{heist_name.title()}** again."
                )
                return

        if user_id in self.active_heists:
            await ctx.send("❌ You already started a heist.")
            return

        min_players, max_players = self.heist_crew_limits.get(heist_name, (1, 3))

        if len(members) < min_players or len(members) > max_players:
            await ctx.send(
                f"❌ This heist requires **{min_players}-{max_players} crew members**."
            )
            return

        crew = [ctx.author]

        for m in members:

            if m.bot:
                await ctx.send("❌ Bots cannot join heists.")
                return

            if m == ctx.author:
                await ctx.send("❌ You cannot tag yourself.")
                return

            crew.append(m)

        self.active_heists[user_id] = {
            "name": heist_name,
            "crew": crew
        }

        self.setups[user_id] = {
            "guns": False,
            "getaway": False,
            "gear": False
        }

        embed = discord.Embed(
            title=f"🏦 {heist_name.title()} Heist Started!",
            description=(
                f"**Crew:** {', '.join([m.mention for m in crew])}\n\n"
                f"Complete setups:\n"
                f"`!setup guns`\n"
                f"`!setup getaway`\n"
                f"`!setup gear`\n\n"
                f"Then start with `!start {heist_name}`"
            ),
            color=discord.Color.gold()
        )

        await ctx.send(embed=embed)

    # ================= HEIST COMMANDS =================

    @commands.command()
    async def fleeca(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "fleeca", members)

    @commands.command()
    async def prisonbreak(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "prisonbreak", members)

    @commands.command()
    async def humanelabs(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "humanelabs", members)

    @commands.command()
    async def seriesa(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "seriesa", members)

    @commands.command()
    async def datab(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "datab", members)

    @commands.command()
    async def bogdan(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "bogdan", members)

    @commands.command()
    async def doomsday(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "doomsday", members)

    @commands.command()
    async def bigscore(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "bigscore", members)

    @commands.command()
    async def cayoperico(self, ctx, *members: discord.Member):
        await self.start_heist(ctx, "cayoperico", members)

    # ================= SETUPS =================

    @commands.command()
    async def setup(self, ctx, setup_type: str):

        user_id = ctx.author.id

        if user_id not in self.active_heists:
            await ctx.send("❌ Start a heist first.")
            return

        setup_type = setup_type.lower()

        if setup_type not in ["guns", "getaway", "gear"]:
            await ctx.send("Valid setups: guns, getaway, gear")
            return

        if self.setups[user_id][setup_type]:
            await ctx.send("⚠ Setup already done.")
            return

        self.setups[user_id][setup_type] = True

        await ctx.send(f"🔧 Setup **{setup_type}** completed.")

    # ================= START HEIST =================

    @commands.command()
    async def start(self, ctx, heist_name: str):

        user_id = ctx.author.id
        heist_name = heist_name.lower()

        if user_id not in self.active_heists:
            await ctx.send("❌ You have no active heist.")
            return

        if user_id in self.running_heists:
            await ctx.send("⏳ Heist already in progress.")
            return

        active_heist = self.active_heists[user_id]["name"]

        if heist_name not in active_heist:
            await ctx.send(
                f"❌ You started **{active_heist.title()}**, not **{heist_name.title()}**."
            )
            return

        if not all(self.setups[user_id].values()):
            await ctx.send("❌ Complete all setups first.")
            return

        self.running_heists.add(user_id)

        crew = self.active_heists[user_id]["crew"]

        await ctx.send("🔫 Crew infiltrating...")
        await asyncio.sleep(2)

        await ctx.send("💣 Drilling vault...")
        await asyncio.sleep(2)

        await ctx.send("🚓 Police incoming...")
        await asyncio.sleep(2)

        # ===== HEIST FAILED =====

        if random.randint(1, 100) > 90:

            host = ctx.author
            fine = random.randint(10000, 40000)

            bal, bank = get_user_balance(str(host.id))
            bank = max(0, bank - fine)

            update_user_balance(str(host.id), bal, bank)

            embed = discord.Embed(
                title="🚔 HEIST FAILED",
                description=(
                    f"The police caught the crew!\n\n"
                    f"{host.mention} **(Heist Host)** was fined **${fine:,}**."
                ),
                color=discord.Color.red()
            )

            embed.set_image(url="https://static.wikia.nocookie.net/gtawiki/images/8/8c/HeistFailed-GTAO.png")

            await ctx.send(embed=embed)

            self.cooldowns[(user_id, active_heist)] = time.time()

            del self.active_heists[user_id]
            del self.setups[user_id]
            self.running_heists.remove(user_id)

            return

        # ===== SUCCESS =====

        reward = self.heist_rewards[active_heist]

        npc_name = "Lester"
        if active_heist == "cayoperico":
            npc_name = "Pavel"

        npc_cut = int(reward * 0.05)
        remaining = reward - npc_cut

        crew_count = len(crew)

        if crew_count == 2:
            percentages = [0.8, 0.15]
        elif crew_count == 3:
            percentages = [0.65, 0.15, 0.15]
        else:
            percentages = [0.5, 0.15, 0.15, 0.15] 

        payout_text = ""

        for i, member in enumerate(crew):

            percent = percentages[i]
            payout = int(remaining * percent)

            bal, bank = get_user_balance(str(member.id))
            update_user_balance(str(member.id), bal, bank + payout)

            payout_text += f"{member.mention} Cut → ${payout:,}\n"

        payout_text += f"\n{npc_name} Cut → ${npc_cut:,}"

        embed = discord.Embed(
            title="💰 HEIST COMPLETED",
            description=payout_text,
            color=discord.Color.green()
        )

        embed.set_image(url=self.heist_images[active_heist])

        await ctx.send(embed=embed)

        self.cooldowns[(user_id, active_heist)] = time.time()

        del self.active_heists[user_id]
        del self.setups[user_id]
        self.running_heists.remove(user_id)
    # ================= HEIST LIST =================

    @commands.command(name="heists", aliases=["heist"])
    async def heists(self, ctx):

        embed = discord.Embed(
            title="💰 Available Heists",
            color=discord.Color.green()
        )

        embed.add_field(
            name="🏦 Fleeca Job",
            value="Reward: **$120,000**\nCrew: 1 player\nCommand: `!fleeca @user`",
            inline=False
        )

        embed.add_field(
            name="🔓 Prison Break",
            value="Reward: **$200,000**\nCrew: 3 players\nCommand: `!prisonbreak @user @user @user`",
            inline=False
        )

        embed.add_field(
            name="🧪 Humane Labs",
            value="Reward: **$1,500,000**\nCrew: 3 players\nCommand: `!humanelabs @user @user @user`",
            inline=False
        )

        embed.add_field(
            name="🚛 Series A Funding",
            value="Reward: **$883,750**\nCrew: 3 players\nCommand: `!seriesa @user @user @user`",
            inline=False
        )

        embed.add_field(
            name="💾 Data Breaches",
            value="Reward: **$1,200,000**\nCrew: 3 players\nCommand: `!datab @user @user @user`",
            inline=False
        )

        embed.add_field(
            name="🚁 Bogdan Problem",
            value="Reward: **$2,200,000**\nCrew: 3 players\nCommand: `!bogdan @user @user @user`",
            inline=False
        )

        embed.add_field(
            name="☢️ Doomsday Scenario",
            value="Reward: **$3,800,000**\nCrew: 3 players\nCommand: `!doomsday @user @user @user`",
            inline=False
        )

        embed.add_field(
            name="💎 The Big Score",
            value="Reward: **$3,800,000**\nCrew: 1-3 players\nCommand: `!bigscore @user`",
            inline=False
        )

        embed.add_field(
            name="🏝 Cayo Perico",
            value="Reward: **$1,200,000**\nCrew: Solo/1-3 players \nRequirement: **Kosatka submarine**\nCommand: `!cayoperico`",
            inline=False
        )

        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Heists(bot))