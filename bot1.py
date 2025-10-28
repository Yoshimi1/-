import discord
from discord import app_commands
from discord.ext import tasks
import json
import random
import os
from datetime import datetime, timedelta
from flask import Flask
from threading import Thread

# ------------------------- Flask для keep-alive -------------------------
app = Flask("")

@app.route("/")
def home():
    return "Бот онлайн!"

def run_flask():
    app.run(host="0.0.0.0", port=8080)

Thread(target=run_flask).start()

# ------------------------- Настройка бота -------------------------
intents = discord.Intents.all()
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

# ------------------------- Проверка файлов -------------------------
if not os.path.exists("economy.json"):
    with open("economy.json", "w") as f:
        json.dump({}, f)
if not os.path.exists("marry.json"):
    with open("marry.json", "w") as f:
        json.dump({}, f)

roles_shop = {
    1: {"role_name": "апатия", "price": 666},
    2: {"role_name": "𝔰𝔦𝔩𝔢𝔫𝔱 𝔥𝔦𝔩𝔩", "price": 500},
    3: {"role_name": "愛はヨシミ", "price": 500},
    4: {"role_name": "𝐬𝐢𝐠𝐚𝐫𝐞𝐭𝐭𝐞𝐬 𝐚𝐟𝐭𝐞𝐫 𝐬𝐞𝐱", "price": 888},
    5: {"role_name": "быстрые пальцы", "price": 1000},
    6: {"role_name": "МилфHunter", "price": 1001},
    7: {"role_name": "ᴀɴᴏɴʏᴍᴏᴜꜱ ᴇᴍʙᴇʀ", "price": 888}
}

# ------------------------- Работа с JSON -------------------------
def load_data():
    if os.stat("economy.json").st_size == 0:
        with open("economy.json", "w") as f:
            json.dump({}, f)
    with open("economy.json", "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            with open("economy.json", "w") as f2:
                json.dump({}, f2)
            return {}

def save_data(data):
    with open("economy.json", "w") as f:
        json.dump(data, f, indent=4)

def load_marry():
    if os.stat("marry.json").st_size == 0:
        with open("marry.json", "w") as f:
            json.dump({}, f)
    with open("marry.json", "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            with open("marry.json", "w") as f2:
                json.dump({}, f2)
            return {}

def save_marry(data):
    with open("marry.json", "w") as f:
        json.dump(data, f, indent=4)

# ------------------------- Пользователи -------------------------
def get_user(user_id):
    users = load_data()
    uid = str(user_id)
    if uid not in users:
        users[uid] = {"wallet":0,"bank":0,"messages":0,"voice":0,"last_timely":"2000-01-01T00:00:00"}
    else:
        users[uid].setdefault("wallet", 0)
        users[uid].setdefault("bank", 0)
        users[uid].setdefault("messages", 0)
        users[uid].setdefault("voice", 0)
        users[uid].setdefault("last_timely", "2000-01-01T00:00:00")
    return users, users[uid]

# ------------------------- Slash команды -------------------------
@tree.command(name="balance", description="Показать баланс пользователя")
async def balance(interaction: discord.Interaction, member: discord.Member=None):
    if member is None: member = interaction.user
    _, user = get_user(member.id)
    await interaction.response.send_message(f"🤍 Баланс {member.display_name}: кошелёк={user['wallet']}$, банк={user['bank']}$")

@tree.command(name="work", description="Заработать деньги")
async def work(interaction: discord.Interaction):
    _, user = get_user(interaction.user.id)
    earnings = random.randint(100,500)
    user["wallet"] += earnings
    save_data(load_data())
    await interaction.response.send_message(f"Ты заработал {earnings}$, {interaction.user.display_name}! 🤍")

@tree.command(name="pay", description="Перевести деньги")
async def pay(interaction: discord.Interaction, member: discord.Member, amount:int):
    _, sender = get_user(interaction.user.id)
    _, receiver = get_user(member.id)
    if sender["wallet"] < amount:
        await interaction.response.send_message("Недостаточно средств 💸")
        return
    sender["wallet"] -= amount
    receiver["wallet"] += amount
    save_data(load_data())
    await interaction.response.send_message(f"Ты перевел {amount}$ пользователю {member.display_name} 🤍")

@tree.command(name="leaderboard", description="Топ богачей")
async def leaderboard(interaction: discord.Interaction):
    users = load_data()
    ranking = sorted(users.items(), key=lambda x:x[1]["wallet"]+x[1]["bank"], reverse=True)
    text=""
    for i,(user_id,data) in enumerate(ranking[:10],start=1):
        member = await bot.fetch_user(int(user_id))
        total = data["wallet"]+data["bank"]
        text += f"{i}. {member.name} — {total}$\n"
    await interaction.response.send_message(f"🤍 **Топ богачей:**\n{text}")

@tree.command(name="shop", description="Посмотреть магазин ролей")
async def shop(interaction: discord.Interaction):
    text="🛒 **Магазин ролей:**\n"
    for num,info in roles_shop.items():
        text+=f"{num}. {info['role_name']} — {info['price']}$\n"
    await interaction.response.send_message(text)

@tree.command(name="buy", description="Купить роль")
async def buy(interaction: discord.Interaction, number:int):
    if number not in roles_shop:
        await interaction.response.send_message("Такой роли нет ❌")
        return
    _, user = get_user(interaction.user.id)
    price = roles_shop[number]["price"]
    if user["wallet"] < price:
        await interaction.response.send_message("Недостаточно денег 💸")
        return
    user["wallet"] -= price
    save_data(load_data())
    role = discord.utils.get(interaction.guild.roles,name=roles_shop[number]["role_name"])
    if role is None:
        await interaction.response.send_message("Роль не найдена! ❌")
        return
    await interaction.user.add_roles(role)
    await interaction.response.send_message(f"Ты купил роль **{role.name}** 🤍")

@tree.command(name="timely", description="Забрать награду раз в 12 часов")
async def timely(interaction: discord.Interaction):
    _, user = get_user(interaction.user.id)
    last=datetime.fromisoformat(user["last_timely"])
    now=datetime.utcnow()
    if now-last>=timedelta(hours=12):
        user["wallet"] += 100
        user["last_timely"] = now.isoformat()
        save_data(load_data())
        await interaction.response.send_message("Ты забрал 100$ награды! 🤍")
    else:
        remaining=timedelta(hours=12)-(now-last)
        hours, remainder = divmod(int(remaining.total_seconds()), 3600)
        minutes = remainder // 60
        await interaction.response.send_message(f"Награда недоступна! Осталось {hours}ч {minutes}м")

@tree.command(name="profile", description="Профиль пользователя")
async def profile(interaction: discord.Interaction, member: discord.Member=None):
    if member is None: member = interaction.user
    _, user = get_user(member.id)
    await interaction.response.send_message(
        f"{member.display_name}: {user['voice']}мин голосового онлайна, {user['messages']} сообщений\nБаланс: {user['wallet']}$"
    )

# ------------------------- Голосовой онлайн -------------------------
@tasks.loop(minutes=1)
async def count_voice():
    for guild in bot.guilds:
        for member in guild.members:
            if member.voice and member.voice.channel:
                _, user = get_user(member.id)
                user["voice"] += 1
                if user["voice"] % 10 == 0:
                    user["wallet"] += 50
    save_data(load_data())

# ------------------------- Подсчёт сообщений -------------------------
@bot.event
async def on_message(message):
    if message.author.bot:
        return
    _, user = get_user(message.author.id)
    user["messages"] += 1
    if user["messages"] % 10 == 0:
        user["wallet"] += 50
    save_data(load_data())

# ------------------------- Запуск -------------------------
@bot.event
async def on_ready():
    await count_voice.start()
    for guild in bot.guilds:
        try:
            await bot.tree.sync(guild=guild)
            print(f"Команды синхронизированы для сервера: {guild.name}")
        except Exception as e:
            print(f"Ошибка синхронизации на {guild.name}: {e}")
    print(f"Бот запущен как {bot.user}")

# ------------------------- Токен -------------------------
TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)

