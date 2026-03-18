from discord.ext import commands
import discord
from collections import Counter

from utils.database_functions import (
    get_user_balance,
    update_user_balance,
    get_user_ownership,
    update_user_ownership,
    add_to_ownership
)

# ================= CategoryView SHOP =================

class CategoryView(discord.ui.View):

    def __init__(self, shop, category_name, items):
        super().__init__(timeout=180)
        self.shop = shop
        self.category_name = category_name
        self.items = items

    def generate_embed(self):

        embed = discord.Embed(
            title=f"🛒 {self.category_name} Shop",
            color=discord.Color.green()
        )

        for item_id, item in self.items.items():
            embed.add_field(
                name=f"{item['name']}",
                value=f"💰 ${item['price']:,}\n`!purchase {self.category_name.lower()} {item_id}`",
                inline=False
            )

        return embed

# ================= MAIN SHOP MENU =================

class ShopMenu(discord.ui.View):

    def __init__(self, shop):
        super().__init__(timeout=180)
        self.shop = shop

    @discord.ui.button(label="Cars", emoji="🚗", style=discord.ButtonStyle.green)
    async def cars(self, interaction: discord.Interaction, button: discord.ui.Button):

        view = CategoryView(self.shop, "Car", self.shop.car_dealership)

        await interaction.response.edit_message(
            embed=view.generate_embed(),
            view=view
        )

    @discord.ui.button(label="Boats", emoji="🚤", style=discord.ButtonStyle.blurple)
    async def boats(self, interaction: discord.Interaction, button: discord.ui.Button):

        view = CategoryView(self.shop, "Boat", self.shop.boat_dealership)

        await interaction.response.edit_message(
            embed=view.generate_embed(),
            view=view
        )

    @discord.ui.button(label="Planes", emoji="✈️", style=discord.ButtonStyle.gray)
    async def planes(self, interaction: discord.Interaction, button: discord.ui.Button):

        view = CategoryView(self.shop, "Air", self.shop.air_dealership)

        await interaction.response.edit_message(
            embed=view.generate_embed(),
            view=view
        )

    @discord.ui.button(label="Items", emoji="📦", style=discord.ButtonStyle.secondary)
    async def items(self, interaction: discord.Interaction, button: discord.ui.Button):

        view = CategoryView(self.shop, "Item", self.shop.item_dealership)

        await interaction.response.edit_message(
            embed=view.generate_embed(),
            view=view
        )

    @discord.ui.button(label="Roles", emoji="💎", style=discord.ButtonStyle.red)
    async def roles(self, interaction: discord.Interaction, button: discord.ui.Button):

        embed = discord.Embed(title="💎 Role Shop", color=discord.Color.gold())

        for role, price in self.shop.item_prices.items():
            embed.add_field(
                name=role.title(),
                value=f"💰 ${price:,}\n`!purchase role \"{role}\"`",
                inline=False
            )

        await interaction.response.edit_message(embed=embed, view=self)

# ================= SHOP COG =================

class Shop(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # ================= ROLE PRICES =================

    item_prices = {
        "master grinder": 100000000,
        "supreme grinder": 70000000,
        "grinder": 50000000
    }

    role_ids = {
        "master grinder": 1479585932926521414,
        "supreme grinder": 1479585829742710934,
        "grinder": 1476633354928521287
    }

    # ================= CARS =================

    car_dealership = {
    "hondac": {
        "name": "Honda Civic",
        "price": 25000,
        "image": "https://hips.hearstapps.com/hmg-prod/images/2025-honda-civic-si-121.jpg"
    },
    "toyotac": {
        "name": "Toyota Corolla",
        "price": 30000,
        "image": "https://hips.hearstapps.com/hmg-prod/images/2025-toyota-corolla.jpg"
    },
    "fordf": {
        "name": "Ford Fusion",
        "price": 35000,
        "image": "https://www.motortrend.com/uploads/sites/5/2018/03/2019-Ford-Fusion.jpg"
    },
    "chevroletm": {
        "name": "Chevrolet Malibu",
        "price": 28000,
        "image": "https://cdn.jdpower.com/JDPA_2020-Chevrolet-Malibu.jpg"
    },
    "ferrarif8": {
        "name": "Ferrari F8 Tributo",
        "price": 3000000,
        "image": "https://cdn.motor1.com/images/mgl/9mP0Z/s1/ferrari-f8-tributo.jpg"
    },
    "lamborghinih": {
        "name": "Lamborghini Huracan",
        "price": 2500000,
        "image": "https://www.lamborghini.com/sites/default/files/huracan.jpg"
    },
    "porsche911": {
        "name": "Porsche 911 Turbo S",
        "price": 2000000,
        "image": "https://newsroom.porsche.com/.imaging/porsche911.jpg"
    },
    "mclaren720s": {
        "name": "McLaren 720S",
        "price": 2200000,
        "image": "https://cars.mclaren.com/720s.jpg"
    },
    "astonmartindbs": {
        "name": "Aston Martin DBS Superleggera",
        "price": 2800000,
        "image": "https://media.drive.com.au/dbs.jpg"
    },
    "bugattichiron": {
        "name": "Bugatti Chiron",
        "price": 5000000,
        "image": "https://cdn.motor1.com/images/mgl/chiron.jpg"
    },
    "koenigseggjesko": {
        "name": "Koenigsegg Jesko",
        "price": 6500000,
        "image": "https://images.squarespace-cdn.com/jesko.jpg"
    }
}

    # ================= BOATS =================

    boat_dealership = {
    "luxuryyacht": {
        "name": "Luxury Yacht",
        "price": 10000000,
        "image": "https://www.superyachttimes.com/yacht.jpg"
    },
    "speedboat": {
        "name": "Speedboat",
        "price": 500000,
        "image": "https://media.istockphoto.com/speedboat.jpg"
    },
    "sailboat": {
        "name": "Sailboat",
        "price": 750000,
        "image": "https://upload.wikimedia.org/wikipedia/commons/sailboat.jpg"
    },
    "kosatka": {
        "name": "Kosatka Submarine",
        "price": 25000000,
        "image": "https://static.wikia.nocookie.net/kosatka.jpg"
    },
    "cargoboat": {
        "name": "Cargo Boat",
        "price": 10000000,
        "image": "https://media.istockphoto.com/cargo-ship.jpg"
    }
}

    # ================= PLANES =================

    air_dealership = {
    "cessna": {
        "name": "Cessna 172",
        "price": 100000,
        "image": "https://upload.wikimedia.org/cessna172.jpg"
    },
    "gulfstream": {
        "name": "Gulfstream G650",
        "price": 65000000,
        "image": "https://upload.wikimedia.org/gulfstream.jpg"
    },
    "boeing787": {
        "name": "Boeing 787",
        "price": 25000000,
        "image": "https://upload.wikimedia.org/boeing787.jpg"
    },
    "piper": {
        "name": "Piper PA-28",
        "price": 120000,
        "image": "https://upload.wikimedia.org/piper-pa28.jpg"
    },
    "cirrus": {
        "name": "Cirrus SR22",
        "price": 500000,
        "image": "https://upload.wikimedia.org/cirrus-sr22.jpg"
    }
}

    # ================= ITEMS =================

    item_dealership = {
        "diploma": {
            "name": "Diploma",
            "price": 10000,
            "image": "https://cdn-icons-png.flaticon.com/512/3135/3135755.png"
        },
        "apartment": {
            "name": "Apartment",
            "price": 200000,
            "image": "https://cdn-icons-png.flaticon.com/512/69/69524.png"
        },
        "autoshop": {
            "name": "Autoshop",
            "price": 1200000,
            "image": "https://cdn-icons-png.flaticon.com/512/743/743922.png"
        }
    }

    # ================= SHOP COMMAND =================

    @commands.command(name="shop", aliases=["store", "shops"])
    async def shop(self, ctx):

        embed = discord.Embed(
            title="🛒 Supermity Shop",
            description="Choose a category below",
            color=discord.Color.green()
        )

        embed.add_field(
            name="Categories",
            value="🚗 Cars\n🚤 Boats\n✈️ Planes\n📦 Items\n💎 Roles",
            inline=False
        )

        await ctx.send(embed=embed, view=ShopMenu(self))
  # ================= GARAGE =================
       
    @commands.command(name="garage")
    async def garage(self, ctx):
        ownership = get_user_ownership(str(ctx.author.id))
        cars = ownership.get("cars", [])

        if not cars:
            return await ctx.send("🚗 You don't own any cars.")

        # Brojimo koliko kojih automobila korisnik ima
        car_counts = Counter(cars)

        embed = discord.Embed(
            title=f"🚗 {ctx.author.display_name}'s Garage",
            description=f"Total vehicles: **{len(cars)}**",
            color=discord.Color.green()
        )

        for car_id, count in car_counts.items():
            car_data = self.car_dealership.get(car_id)
            if car_data:
                embed.add_field(
                    name=f"{car_data['name']} (x{count})",
                    value=f"ID: `{car_id}`",
                    inline=False
                )

        await ctx.send(embed=embed)

    # ================= HARBOR =================
    @commands.command(name="harbor")
    async def harbor(self, ctx):
        ownership = get_user_ownership(str(ctx.author.id))
        boats = ownership.get("boats", [])

        if not boats:
            return await ctx.send("🚤 You don't own any boats.")

        boat_counts = Counter(boats)

        embed = discord.Embed(
            title=f"🚤 {ctx.author.display_name}'s Harbor",
            description=f"Total boats: **{len(boats)}**",
            color=discord.Color.blue()
        )

        for boat_id, count in boat_counts.items():
            boat_data = self.boat_dealership.get(boat_id)
            if boat_data:
                embed.add_field(
                    name=f"{boat_data['name']} (x{count})",
                    value=f"ID: `{boat_id}`",
                    inline=False
                )

        await ctx.send(embed=embed)

    # ================= HANGAR =================
    @commands.command(name="hangar")
    async def hangar(self, ctx):
        ownership = get_user_ownership(str(ctx.author.id))
        planes = ownership.get("planes", [])

        if not planes:
            return await ctx.send("✈️ You don't own any planes.")

        plane_counts = Counter(planes)

        embed = discord.Embed(
            title=f"✈️ {ctx.author.display_name}'s Hangar",
            description=f"Total aircraft: **{len(planes)}**",
            color=discord.Color.light_grey()
        )

        for plane_id, count in plane_counts.items():
            plane_data = self.air_dealership.get(plane_id)
            if plane_data:
                embed.add_field(
                    name=f"{plane_data['name']} (x{count})",
                    value=f"ID: `{plane_id}`",
                    inline=False
                )

        await ctx.send(embed=embed)
    # ================= PURCHASE =================

    @commands.command()
    async def purchase(self, ctx, category: str, item_name: str):

        user_id = str(ctx.author.id)
        balance, bank = get_user_balance(user_id)

        category = category.lower()
        item_name = item_name.lower()

        if category == "car":
            item = self.car_dealership.get(item_name)

        elif category == "boat":
            item = self.boat_dealership.get(item_name)

        elif category == "air":
            item = self.air_dealership.get(item_name)

        elif category == "item":
            item = self.item_dealership.get(item_name)

        elif category == "role":

            price = self.item_prices.get(item_name)

            if not price:
                await ctx.send("Role not found.")
                return

            if balance < price:
                await ctx.send("Not enough coins.")
                return

            role = ctx.guild.get_role(self.role_ids[item_name])

            await ctx.author.add_roles(role)

            update_user_balance(user_id, balance - price, bank)

            await ctx.send(f"You bought **{role.name}** role.")
            return

        else:
            await ctx.send("Invalid category.")
            return

        if not item:
            await ctx.send("Item not found.")
            return

        if balance < item["price"]:
            await ctx.send("Not enough coins.")
            return

        update_user_balance(user_id, balance - item["price"], bank)

        if category in ["car", "boat", "air"]:
            add_to_ownership(user_id, category, item_name)

        elif category == "item":
            ownership = get_user_ownership(user_id)
            ownership[item_name] = True
            update_user_ownership(user_id, ownership)

        await ctx.send(f"You bought **{item['name']}**!")

async def setup(bot):
    await bot.add_cog(Shop(bot))
    print("Shop cog setup complete")