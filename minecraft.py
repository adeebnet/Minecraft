import discord
import random
from discord.ext import commands
from recipes import recipes
from config import TOKEN_DISCORD
from collections import Counter

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

amount = random.randint(1, 3)

# INVENTORY PER USER
inventories = {}

def get_inv(user_id):
    if user_id not in inventories:
        inventories[user_id] = []
    return inventories[user_id]

def format_inventory(inv_list):
    counter = Counter(inv_list)
    return [f"{count} {item}" for item, count in counter.items()]

@bot.command(name='command')
async def command(ctx):
    help_message = """
Gunakan perintah:
!mine → menambang
!cut → menebang kayu
!fish → memancing

Resep crafting:
• plank → 1 wood (dari !cut)
• stick → 1 plank (dari crafting)
• stone_pickaxe → 2 stick + 3 stone
• iron_pickaxe → 2 stick + 3 iron
• gold_pickaxe → 2 stick + 3 gold
• diamond_pickaxe → 2 stick + 3 diamond
"""
    await ctx.send(help_message)


@bot.command() # FUNGSI MINING
async def mine(ctx):
    inv = get_inv(ctx.author.id)

    loot = random.randint(1, 5)
    ore_chance = random.randint(1, 10)

    if loot >= 4:
        if ore_chance <= 5:
            inv.append("iron")
            await ctx.send("Anda mendapatkan **Iron**")
            await ctx.send(file=discord.File("images/iron.png"))

        if ore_chance <= 8 and ore_chance >= 6:
            inv.append("gold")
            await ctx.send("Anda mendapatkan **Gold**")
            await ctx.send(file=discord.File("images/gold.png"))

        if ore_chance <= 10 and ore_chance >= 9:
            inv.append("diamond")
            await ctx.send("Anda mendapatkan **DIAMOND !!!**")
            await ctx.send(file=discord.File("images/diamond.png"))
    else:
        for a in range(amount):
            inv.append("stone")
            await ctx.send("Anda mendapatkan **Stone**")
        await ctx.send(file=discord.File("images/stone.jpeg"))

@bot.command()
async def cut(ctx):
    inv = get_inv(ctx.author.id)

    for a in range(amount):
        inv.append("wood")
        await ctx.send("Anda mendapatkan **Wood**")
    await ctx.send(file=discord.File("images/wood.jpeg"))

@bot.command()
async def fish(ctx):
    inv = get_inv(ctx.author.id)

    fish_loot = random.randint(1, 4)
    if fish_loot == 1:
        inv.append("cod")
        await ctx.send("Anda mendapatkan **Cod Fish**")
        await ctx.send(file=discord.File("images/fish.png"))

    if fish_loot == 2:
        inv.append("salmon")
        await ctx.send("Anda mendapatkan **Salmon Fish**")
        await ctx.send(file=discord.File("images/salmon.jpeg"))

    if fish_loot == 3:
        inv.append("tropical")
        await ctx.send("Anda mendapatkan **Tropical Fish**")
        await ctx.send(file=discord.File("images/tropical.jpeg"))

    if fish_loot == 4:
        inv.append("puffer")
        await ctx.send("Anda mendapatkan **Puffer Fish**")
        await ctx.send(file=discord.File("images/puffer.jpeg"))

@bot.command() # MENGHAPUS/MEMBUANG ITEM DI DALAM INVENTORY
async def remove(ctx, item: str):
    item = item.lower()
    inv = get_inv(ctx.author.id)

    # cari item dengan case-insensitive
    for i in inv:
        if i.lower() == item:
            inv.remove(i)
            await ctx.send(f"{item} sudah dihapus dari inventory.")
            return

    await ctx.send("Item itu tidak ada di inventory.")

@bot.command()
async def inventory(ctx):
    inv = get_inv(ctx.author.id)

    if not inv:
        await ctx.send("Inventory kamu kosong.")
        return

    formatted = format_inventory(inv)

    await ctx.send("Inventory kamu: " + ", ".join(formatted))

@bot.command() # SISTEM CRAFTING
async def craft(ctx, item: str):
    item = item.lower()
    user_id = ctx.author.id
    inv = get_inv(user_id)

    if item not in recipes:
        await ctx.send("Item itu tidak ada di daftar crafting.")
        return

    needed = recipes[item]["requires"]

    # Buat hitung jumlah setiap item di inventory
    inv_count = {}
    for i in inv:
        name = i.lower()
        inv_count[name] = inv_count.get(name, 0) + 1

    # CEK KEKURANGAN
    missing = []
    for bahan, jumlah in needed.items():
        if inv_count.get(bahan.lower(), 0) < jumlah:
            kurang = jumlah - inv_count.get(bahan.lower(), 0)
            missing.append(f"{bahan} kurang {kurang}")

    if missing:
        await ctx.send("Bahan kurang:\n" + "\n".join(missing))
        return

    # HAPUS BAHAN SESUAI JUMLAH
    for bahan, jumlah in needed.items():
        count = jumlah
        bahan = bahan.lower()
        # hapus sebanyak jumlah yang dibutuhkan
        for i in list(inv):
            if i.lower() == bahan and count > 0:
                inv.remove(i)
                count -= 1

    # TAMBAH HASIL CRAFT
    inv.append(item)

    # KIRIM GAMBAR
    file_name = recipes[item]["image"]
    file_path = f"images/{file_name}"

    embed = discord.Embed(title=f"{item} berhasil dibuat!")
    embed.set_image(url="attachment://" + file_name)

    file = discord.File(file_path, filename=file_name)

    await ctx.send(embed=embed, file=file)

bot.run(TOKEN_DISCORD)