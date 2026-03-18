from discord.ext import commands, tasks
import discord

from utils.database_functions import (
    get_user_balance,
    update_user_balance,
    get_user_labs,
    update_user_labs,
    get_lab_capacity,
    add_lab_storage,
    ensure_lab_user_exists,
    get_all_lab_users
)


class Labs(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.production_loop.start()

    # ================= LAB CONFIG =================

    labs = {

        "meth": {
            "price": 10000000,
            "product_value": 40000,
            "cook_salary": 600,
            "products_per_cook": 1
        },

        "coke": {
            "price": 13000000,
            "product_value": 45000,
            "cook_salary": 900,
            "products_per_cook": 1
        },

        "weed": {
            "price": 8000000,
            "product_value": 20000,
            "cook_salary": 700,
            "products_per_cook": 1
        },

        "heroin": {
            "price": 20000000,
            "product_value": 70000,
            "cook_salary": 1000,
            "products_per_cook": 1
        }
    }

# ================= LAB LIST =================

    @commands.command()
    async def lablist(self, ctx):

        embed = discord.Embed(
            title="🧪 Drug Laboratories",
            color=discord.Color.purple()
        )

        embed.set_image(
            url="https://static.wikia.nocookie.net/breakingbad/images/a/a4/BB_305_04.png"
        )

        for lab, data in self.labs.items():

            embed.add_field(
                name=f"{lab.title()} Lab",
                value=f"Price: **${data['price']:,}**\n`!buy lab {lab}`",
                inline=False
            )

        await ctx.send(embed=embed)

# ================= BUY LAB =================

    @commands.group(invoke_without_command=True)
    async def buy(self, ctx):
        await ctx.send("Usage: `!buy lab <meth/coke/weed/heroin>`")

    @buy.command()
    async def lab(self, ctx, lab_name: str):

        user_id = str(ctx.author.id)
        lab_name = lab_name.lower()

        if lab_name not in self.labs:
            await ctx.send("❌ Invalid lab.")
            return

        ensure_lab_user_exists(user_id)
        data = get_user_labs(user_id)

        if data[f"{lab_name}_lab"]:
            await ctx.send("❌ You already own this lab.")
            return

        price = self.labs[lab_name]["price"]

        bal, bank = get_user_balance(user_id)

        if bank < price:
            await ctx.send("❌ Not enough money.")
            return

        update_user_balance(user_id, bal, bank - price)

        data[f"{lab_name}_lab"] = 1
        update_user_labs(user_id, data)

        await ctx.send(f"🧪 You purchased **{lab_name.title()} Lab** for **${price:,}**!")

    # ================= CARTEL GUIDE =================

    @commands.command()
    async def helpbusiness(self, ctx):

        embed = discord.Embed(
            title="🧪 Cartel Guide",
            description="How to start your illegal business empire.",
            color=discord.Color.purple()
        )

        embed.add_field(
            name="1️⃣ Start a Company",
            value=(
                "`!startbusiness`\n"
                "`!name <company name>`\n\n"
                "Starting a company costs **$50,000**."
            ),
            inline=False
        )

        embed.add_field(
            name="2️⃣ Buy a Lab",
            value=(
                "`!lablist` → view labs\n"
                "`!purchase lab meth`\n"
                "`!purchase lab coke`\n"
                "`!purchase lab weed`\n"
                "`!purchase lab heroin`"
            ),
            inline=False
        )
        embed.add_field(
            name="2️⃣ Buy a Storage",
            value=(
                "`!buystorage <lab>`\n\n"
                "Example:\n"
                "`!buystorage meth`\n\n"
                "Storage increases lab capacity by 10 products.\n"
                "Cost: **$2,000,000**"
            ),
            inline=False
        )

        embed.add_field(
            name="3️⃣ Hire Workers",
            value=(
                "`!hirecook <lab>`\n\n"
                "Example:\n"
                "`!hirecook meth`"
            ),
            inline=False
        )

        embed.add_field(
            name="4️⃣ Start Production",
            value=(
                "`!startproduction <lab> (Costs 50k)`\n\n"
                "Example:\n"
                "`!startproduction meth`\n\n"
                "Labs produce product every **5 minutes**."
            ),
            inline=False
        )

        embed.add_field(
            name="5️⃣ Check Your Lab",
            value=(
                "`!methlab`\n"
                "`!cokelab`\n"
                "`!weedlab`\n"
                "`!heroinlab`"
            ),
            inline=False
        )

        embed.add_field(
            name="6️⃣ Launder Your Money",
            value=(
                "`To launder money you need to own an business`\n\n"
                "`!business`\n\n"
                "`!launder <drug>`\n\n"
                "Example:\n"
                "`!launder meth`"
            ),
            inline=False
        )

        embed.set_footer(
            text="Tip: Buy businesses like Gas Stations or Restaurants to reduce laundering tax."
        )

        await ctx.send(embed=embed)

# ================= START PRODUCTION =================

    @commands.command()
    async def startproduction(self, ctx, lab):

        user_id = str(ctx.author.id)
        lab = lab.lower()

        if lab not in self.labs:
            await ctx.send("❌ Invalid lab.")
            return

        ensure_lab_user_exists(user_id)
        data = get_user_labs(user_id)

        if not data[f"{lab}_lab"]:
            await ctx.send("❌ You don't own this lab.")
            return

        if data[f"{lab}_running"]:
            await ctx.send(f"⚙ **{lab.title()} Lab** is already producing.")
            return

        if data[f"{lab}_cooks"] == 0:
            await ctx.send("❌ You need to hire cooks first.")
            return

        data[f"{lab}_running"] = 1
        update_user_labs(user_id, data)

        await ctx.send(f"🧪 **{lab.title()} Lab** production started.")

# ================= HIRE COOK =================

    @commands.command()
    async def hirecook(self, ctx, lab):

        user_id = str(ctx.author.id)
        lab = lab.lower()

        if lab not in self.labs:
            await ctx.send("❌ Invalid lab.")
            return

        ensure_lab_user_exists(user_id)
        data = get_user_labs(user_id)

        if not data[f"{lab}_lab"]:
            await ctx.send("❌ You don't own this lab.")
            return

        if data[f"{lab}_cooks"] >= 10:
            await ctx.send("❌ Maximum cooks reached.")
            return

        data[f"{lab}_cooks"] += 1
        update_user_labs(user_id, data)

        await ctx.send(f"👨‍🍳 Cook hired for **{lab.title()} Lab**.")

# ================= STORAGE =================

    @commands.command()
    async def buystorage(self, ctx, lab):

        user_id = str(ctx.author.id)
        lab = lab.lower()

        if lab not in self.labs:
            await ctx.send("❌ Invalid lab.")
            return

        price = 2000000
        bal, bank = get_user_balance(user_id)

        if bank < price:
            await ctx.send("❌ Not enough money.")
            return

        success = add_lab_storage(user_id, lab)

        if not success:
            await ctx.send("❌ Maximum storage reached.")
            return

        update_user_balance(user_id, bal, bank - price)

        capacity = get_lab_capacity(user_id, lab)

        await ctx.send(f"📦 Storage purchased for 2 million.\nCapacity: **{capacity} products**")

# ================= AUTO PRODUCTION =================

    @tasks.loop(minutes=10)
    async def production_loop(self):

        users = get_all_lab_users()

        for user_id in users:

            data = get_user_labs(user_id)

            if not data:
                continue

            for lab in self.labs:

                if not data[f"{lab}_running"]:
                    continue

                cooks = data[f"{lab}_cooks"]

                if cooks == 0:
                    continue

                capacity = get_lab_capacity(user_id, lab)
                current_stock = data[f"{lab}_stock"]

                if current_stock >= capacity:
                    data[f"{lab}_running"] = 0
                    continue

                products = cooks * self.labs[lab]["products_per_cook"]

                space_left = capacity - current_stock
                products = min(products, space_left)

                data[f"{lab}_stock"] += products

            update_user_labs(user_id, data)

    @production_loop.before_loop
    async def before_production(self):
        await self.bot.wait_until_ready()

# ================= LAUNDER =================

    @commands.command()
    async def launder(self, ctx, drug):

        user_id = str(ctx.author.id)
        drug = drug.lower()

        if drug not in self.labs:
            await ctx.send("❌ Invalid drug.")
            return

        data = get_user_labs(user_id)
        stock = data[f"{drug}_stock"]

        if stock <= 0:
            await ctx.send("❌ No product.")
            return

        product_value = self.labs[drug]["product_value"]
        cook_salary = self.labs[drug]["cook_salary"]
        cooks = data[f"{drug}_cooks"]

        total_value = stock * product_value
        salary_paid = cooks * cook_salary * stock
        net = total_value - salary_paid

        bal, bank = get_user_balance(user_id)
        update_user_balance(user_id, bal, bank + net)

        data[f"{drug}_stock"] = 0
        update_user_labs(user_id, data)

        embed = discord.Embed(title="💰 Laundering Complete", color=discord.Color.green())

        embed.add_field(name="Products", value=stock)
        embed.add_field(name="Product Value", value=f"${total_value:,}")
        embed.add_field(name="Cook Salaries", value=f"${salary_paid:,}")
        embed.add_field(name="Net Profit", value=f"${net:,}")
        embed.set_image(
            url="https://media.istockphoto.com/id/1008108400/photo/anonymous-business-partners-making-handshake-in-shadow.jpg?s=612x612&w=0&k=20&c=-Md19vgj9l76aK2ligP-FmVowayfiDxFGLjqIJMJn48="
        )
        await ctx.send(embed=embed)

# ================= LAB STATUS =================

    async def lab_stats(self, ctx, lab):

        data = get_user_labs(str(ctx.author.id))

        stock = data[f"{lab}_stock"]
        cooks = data[f"{lab}_cooks"]
        running = bool(data[f"{lab}_running"])
        capacity = get_lab_capacity(str(ctx.author.id), lab)

        value = stock * self.labs[lab]["product_value"]

        embed = discord.Embed(title=f"{lab.title()} Lab", color=discord.Color.green())

        embed.add_field(name="👨‍🍳 Cooks", value=cooks)
        embed.add_field(name="📦 Products", value=f"{stock}/{capacity}")
        embed.add_field(name="💰 Stored Value", value=f"${value:,}")
        embed.add_field(name="⚙ Running", value=running)

        embed.set_image(
            url="https://static.wikia.nocookie.net/breakingbad/images/a/a4/BB_305_04.png"
        )
        await ctx.send(embed=embed)

    @commands.command()
    async def methlab(self, ctx):
        await self.lab_stats(ctx, "meth")

    @commands.command()
    async def cokelab(self, ctx):
        await self.lab_stats(ctx, "coke")

    @commands.command()
    async def weedlab(self, ctx):
        await self.lab_stats(ctx, "weed")

    @commands.command()
    async def heroinlab(self, ctx):
        await self.lab_stats(ctx, "heroin")


async def setup(bot):
    await bot.add_cog(Labs(bot))
