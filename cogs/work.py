from discord.ext import commands
import discord

from utils.database_functions import (
    get_user_balance,
    update_user_balance,
    get_user_ownership,
    get_user_job,
    update_user_job,
    get_job_level,
    update_job_level
)


class Work(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.user_shifts = {}

    # ================= JOB DATA =================

    job_data = {

        "gardener": {
            "titles": ["Gardener", "Landscaper", "Supervisor"],
            "pay": [1000, 18000, 250000]
        },

        "teacher": {
            "titles": ["Teacher", "Professor", "Principal"],
            "pay": [2000, 35000, 200000]
        },

        "officer": {
            "titles": ["Officer", "Detective", "Chief"],
            "pay": [3000, 45000, 300000]
        },

        "developer": {
            "titles": ["Junior Developer", "Developer", "Senior Developer"],
            "pay": [5000, 75000, 200000]
        },

        "doctor": {
            "titles": ["Doctor", "Surgeon", "Chief Doctor"],
            "pay": [4000, 60000, 400000]
        },

        "nurse": {
            "titles": ["Nurse", "Head Nurse", "Hospital Manager"],
            "pay": [2500, 40000, 600000]
        }
    }

    diploma_jobs = ["developer", "doctor", "nurse", "teacher", "officer"]

    # ================= JOB LIST =================

    @commands.command()
    async def jobs(self, ctx):

        embed = discord.Embed(
            title="💼 Available Jobs",
            color=discord.Color.green()
        )

        for job, data in self.job_data.items():

            requirement = "📜 Diploma required" if job in self.diploma_jobs else "No requirements"

            embed.add_field(
                name=data["titles"][0],
                value=f"💰 Starting Pay: {data['pay'][0]:,}\n{requirement}",
                inline=False
            )

        embed.set_footer(text="Use !work <job> to apply")

        await ctx.send(embed=embed)

    # ================= APPLY =================

    @commands.command()
    async def work(self, ctx, job: str = None):

        user_id = str(ctx.author.id)

        if job is None:
            await ctx.send("Use **!jobs** to see available jobs.")
            return

        job = job.lower()

        if job not in self.job_data:
            await ctx.send("❌ Job does not exist.")
            return

        ownership = get_user_ownership(user_id)

        if job in self.diploma_jobs and not ownership["diploma"]:
            await ctx.send("❌ You need a **Diploma** for this job.")
            return

        update_user_job(user_id, job)
        update_job_level(user_id, 1)

        self.user_shifts[user_id] = 0

        await ctx.send(
            f"✅ {ctx.author.mention} is now working as **{self.job_data[job]['titles'][0]}**."
        )

    # ================= SHIFT =================

    @commands.command()
    @commands.cooldown(1, 1800, commands.BucketType.user)
    async def shift(self, ctx):

        user_id = str(ctx.author.id)

        job = get_user_job(user_id)

        if not job:
            await ctx.send("❌ You don't have a job. Use **!jobs**.")
            return

        level = get_job_level(user_id)

        data = self.job_data[job]

        pay = data["pay"][level - 1]
        title = data["titles"][level - 1]

        balance, bank = get_user_balance(user_id)

        new_bank = bank + pay

        update_user_balance(user_id, balance, new_bank)

        # count shifts
        self.user_shifts[user_id] = self.user_shifts.get(user_id, 0) + 1

        promotion_text = ""

        if self.user_shifts[user_id] >= 10 and level < 3:

            level += 1
            update_job_level(user_id, level)

            self.user_shifts[user_id] = 0

            new_title = data["titles"][level - 1]

            promotion_text = f"\n\n🎉 **PROMOTION!** You are now **{new_title}**!"

        embed = discord.Embed(
            title="💼 Shift Completed",
            description=(
                f"{ctx.author.mention} worked as **{title}**\n\n"
                f"💰 Earned: **{pay:,} dollars**"
                f"{promotion_text}"
            ),
            color=discord.Color.green()
        )

        await ctx.send(embed=embed)

    # ================= COOLDOWN =================

    @shift.error
    async def shift_error(self, ctx, error):

        if isinstance(error, commands.CommandOnCooldown):

            minutes = int(error.retry_after // 60)
            seconds = int(error.retry_after % 60)

            await ctx.send(
                f"⏳ Wait **{minutes}m {seconds}s** before your next shift."
            )


async def setup(bot):
    await bot.add_cog(Work(bot))