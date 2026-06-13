import discord
from discord.ext import commands
import random

intents = discord.Intents.default()
intents.message_content = True

# បង្កើត Bot មិនប្រកាន់អក្សរតូចធំ និងបិទ help ចាស់របស់ Discord ចោល
bot = commands.Bot(command_prefix="!", intents=intents, case_insensitive=True, help_command=None)

# Database រក្សាទុកទិន្នន័យអ្នកលេងបណ្តោះអាសន្ន
user_data = {}

# --- ទិន្នន័យហ្គេមដែលកែច្នៃថ្មី (មិនតាមគំរូគេ) ---
MY_ANIMALS = ["🐱 ឆ្មាស្រុក", "🐶 ឆ្កែព្រាន", "🐒 ស្វាសញ៉េញ", "🦌 ក្តាន់ញ៉ាំ", "🐅 ខ្លាធំដំបង", "🦅 សត្វគ្រុឌទិព្វ"]
MY_ENEMIES = [
    {"name": "👻 ព្រាយអាប (Ghost)", "hp": 400, "atk": 30, "level": 10},
    {"name": "🐍 ស្តេចនាគ (Naga)", "hp": 550, "atk": 45, "level": 15},
    {"name": "👹 យក្សចិត្តអាក្រក់ (Ogre)", "hp": 700, "atk": 60, "level": 20}
]
MY_SHOP = {
    "1": {"name": "🗡️ កាំបិតបន្ទាយ (Dagger)", "price": 80, "atk_bonus": 10},
    "2": {"name": "🏹 ធ្នូទិព្វ (Magic Bow)", "price": 250, "atk_bonus": 30},
    "3": {"name": "⚔️ ព្រះខ័នជ័យ (Sacred Sword)", "price": 700, "atk_bonus": 65}
}

def get_user(user_id):
    if user_id not in user_data:
        user_data[user_id] = {
            "cash": 200,        # ដើមទុនដំបូង
            "zoo": {},          # បញ្ជីសត្វដែលចាប់បាន
            "team": [],         # ក្រុមសត្វសម្រាប់ទៅ Battle (អតិបរមា ៣)
            "weapon": None,     # អាវុធដែលបំពាក់
            "spouse": None      # ដៃគូរៀបការ
        }
    return user_data[user_id]

@bot.event
async def on_ready():
    print(f"==========================================")
    print(f"🤖 {bot.user.name} កំពុងអនឡាញ និងត្រៀមខ្លួនរួចរាល់!")
    print(f"✨ នេះជាកូដថ្មីជារបស់យើងផ្ទាល់។ វាយ !help ដើម្បីមើល")
    print(f"==========================================")

# ប្រព័ន្ធចាប់កំហុសពេលអ្នកលេងវាយ Spam លឿនពេក (Cooldown)
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"⏰ **{ctx.author.name}**! ដើរលឿនពេកហើយ រង់ចាំ **{error.retry_after:.1f}** វិនាទីទៀតសិនណា។")
        return
    raise error

@bot.event
async def on_message(message):
    if message.author == bot.user: return
    await bot.process_commands(message)


# ================= 1. HELP MENU (កែសម្រួលថ្មី) =================
@bot.command(name="help", aliases=["h"])
async def help_menu(ctx):
    embed = discord.Embed(
        title="🔮 Toka Game Bot Help Menu 🔮",
        description="សូមស្វាគមន៍មកកាន់ហ្គេមបក្សីបរបាញ់ និងប្រយុទ្ធសត្វជើងខ្លាំង!\nបញ្ជាទាំងអស់ត្រូវផ្តើមដោយសញ្ញា `!`",
        color=discord.Color.purple()
    )
    
    embed.add_field(name="🐾 ក្រុមបរបាញ់ (Animals)", value="`!hunt` - ចេញទៅបរបាញ់សត្វ\n`!zoo` - មើលសួនសត្វរបស់អ្នក\n`!battle` ឬ `!b` - នាំក្រុមសត្វទៅប្រយុទ្ធ", inline=False)
    embed.add_field(name="💰 សេដ្ឋកិច្ច និងហាង (Shop)", value="`!cash` - ពិនិត្យមើលលុយ និងអាវុធ\n`!shop` - មើលហាងលក់អាវុធ\n`!buy [លេខ]` - ទិញអាវុធបង្កើនកម្លាំងវាយ", inline=False)
    embed.add_field(name="🎲 ការផ្សងសំណាង (Gamble)", value="`!gamble [ចំនួន/all]` - ភ្នាល់កាក់ចាញ់ឈ្នះ", inline=False)
    embed.add_field(name="💖 ទំនាក់ទំនង (Profile)", value="`!marry [@user]` - សុំអ្នកលេងផ្សេងរៀបការ\n`!divorce` - លែងលះដើរផ្លូវរៀងខ្លួន", inline=False)
    
    embed.set_footer(text=f"តំឡើងដោយជោគជ័យ • វាយ !ping ដើម្បីតេស្តល្បឿន")
    await ctx.send(embed=embed)


# ================= 2. HUNT COMMAND (COOLDOWN 10s) =================
@bot.command(name="hunt")
@commands.cooldown(1, 10, commands.BucketType.user)
async def hunt(ctx):
    user = get_user(ctx.author.id)
    
    # ចៃដន្យសត្វចំនួន ៥ ក្បាល
    found = [random.choice(MY_ANIMALS) for _ in range(5)]
    lucky_animal = found[0]
    
    # ថែមចូលសួនសត្វ
    user["zoo"][lucky_animal] = user["zoo"].get(lucky_animal, 0) + 1
    
    # រៀបចំចូលក្រុម Battle (បើមិនទាន់មាន)
    if not any(a['name'] == lucky_animal for a in user["team"]):
        if len(user["team"]) >= 3:
            user["team"].pop(0)
        user["team"].append({"name": lucky_animal, "level": 1, "xp": 0, "max_hp": 450, "atk": 30})
        
    gained_xp = random.randint(200, 400)
    gained_cash = random.randint(20, 40)
    user["cash"] += gained_cash
    
    # ឡើង Level សត្វក្នុងក្រុម
    for animal in user["team"]:
        animal["xp"] += gained_xp
        if animal["xp"] >= 1000:
            animal["level"] += 1
            animal["xp"] = 0
            animal["max_hp"] += 50
            animal["atk"] += 8

    embed = discord.Embed(
        description=f"🌲 | **{ctx.author.name}** បានដើរចូលព្រៃចម្លែក...\n"
                    f"| រកឃើញសត្វ៖ {' '.join(found)}\n"
                    f"| 🪙 ទទួលបាន៖ **+{gained_cash} កាក់** និង **+{gained_xp} XP** ទៅលើក្រុមរបស់អ្នក!",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)


# ================= 3. BATTLE COMMAND (COOLDOWN 20s) =================
@bot.command(name="battle", aliases=["b"])
@commands.cooldown(1, 20, commands.BucketType.user)
async def battle(ctx):
    user = get_user(ctx.author.id)
    
    if len(user["team"]) < 3:
        ctx.command.reset_cooldown(ctx)
        await ctx.send("❌ ក្រុមរបស់អ្នកត្រូវមានសត្វយ៉ាងហោចណាស់ ៣ ក្បាលសិន! វាយ `!hunt` ដើម្បីរកបន្ថែម។")
        return

    # បូកកម្លាំងអាវុធ
    bonus_atk = 0
    w_name = "ដៃទទេ"
    if user["weapon"]:
        w_name = user["weapon"]
        for w in MY_SHOP.values():
            if w["name"] == w_name:
                bonus_atk = w["atk_bonus"]

    # រៀបចំភាគីទាំងសងខាង
    my_team = []
    for a in user["team"]:
        my_team.append({"name": a["name"], "level": a["level"], "hp": a["max_hp"], "max_hp": a["max_hp"], "atk": a["atk"] + bonus_atk})

    enemy_team = [dict(e) for e in MY_ENEMIES]

    embed = discord.Embed(title=f"⚔️ សមរភូមិប្រយុទ្ធរបស់ {ctx.author.name} បានចាប់ផ្តើម!", color=discord.Color.red())
    embed.add_field(name="🛡️ ក្រុមរបស់អ្នក", value="\n".join([f"Lvl {a['level']} {a['name']} ({w_name})" for a in my_team]), inline=True)
    embed.add_field(name="😈 ក្រុមបិសាច", value="\n".join([f"Lvl {e['level']} {e['name']}" for e in enemy_team]), inline=True)

    # វាយគ្នាជាវេន
    round_count = 0
    while any(p["hp"] > 0 for p in my_team) and any(e["hp"] > 0 for e in enemy_team):
        round_count += 1
        if round_count > 10: break
        
        for p in my_team:
            if p["hp"] > 0:
                targets = [e for e in enemy_team if e["hp"] > 0]
                if targets: random.choice(targets)["hp"] -= random.randint(p["atk"]-5, p["atk"]+5)
                
        for e in enemy_team:
            if e["hp"] > 0:
                targets = [p for p in my_team if p["hp"] > 0]
                if targets: random.choice(targets)["hp"] -= random.randint(e["atk"]-5, e["atk"]+5)

    # បង្ហាញលទ្ធផល
    if any(p["hp"] > 0 for p in my_team):
        embed.set_footer(text=f"🎉 មហាសាទរ! អ្នកបានឈ្នះក្រុមបិសាចហើយ! | ទទួលបាន +150 កាក់")
        user["cash"] += 150
    else:
        embed.set_footer(text=f"💀 ក្រុមរបស់អ្នកបានសន្លប់អស់ហើយ! ព្យាយាមម្តងទៀតពេលក្រោយ។")
        
    await ctx.send(embed=embed)


# ================= 4. SHOP & BUY COMMANDS =================
@bot.command(name="shop")
async def shop(ctx):
    embed = discord.Embed(title="🛒 ហាងលក់អាវុធបុរាណ (Weapon Shop)", color=discord.Color.gold())
    for num, item in MY_SHOP.items():
        embed.add_field(name=f"លេខ {num}. {item['name']}", value=f"តម្លៃ៖ **{item['price']}** កាក់ | បង្កើនកម្លាំង៖ **+{item['atk_bonus']} ATK**", inline=False)
    embed.set_footer(text="វាយពាក្យ !buy [លេខ] ដើម្បីទិញ។ ឧទហរណ៍៖ !buy 1")
    await ctx.send(embed=embed)

@bot.command(name="buy")
async def buy(ctx, num: str = None):
    if not num or num not in MY_SHOP:
        await ctx.send("❌ សូមបញ្ជាក់លេខទំនិញឱ្យត្រូវក្នុងហាង! ឧទាហរណ៍៖ `!buy 1`")
        return
    user = get_user(ctx.author.id)
    item = MY_SHOP[num]
    
    if user["cash"] < item["price"]:
        await ctx.send("❌ អ្នកមិនមានកាក់គ្រប់គ្រាន់សម្រាប់ទិញអាវុធនេះទេ។")
        return
        
    user["cash"] -= item["price"]
    user["weapon"] = item["name"]
    await ctx.send(f"🎉 ជោគជ័យ! អ្នកបានទិញ **{item['name']}** និងបំពាក់ឱ្យក្រុមសត្វរួចរាល់ហើយ។")


# ================= 5. OTHER COMMANDS =================
@bot.command(name="zoo")
async def zoo(ctx):
    user = get_user(ctx.author.id)
    if not user["zoo"]:
        await ctx.send("🎒 សួនសត្វរបស់អ្នកមិនទាន់មានសត្វណាដេកនៅឡើយទេ។ វាយ `!hunt` សិន!")
        return
    embed = discord.Embed(title=f"🎒 សួនសត្វរបស់ {ctx.author.name}", color=discord.Color.blue())
    embed.description = "".join([f"{anim} x{count}\n" for anim, count in user["zoo"].items()])
    await ctx.send(embed=embed)

@bot.command(name="cash")
async def cash(ctx):
    user = get_user(ctx.author.id)
    w = user["weapon"] if user["weapon"] else "ដៃទទេ"
    await ctx.send(f"💰 **{ctx.author.name}** មានកាក់៖ **{user['cash']}** 🪙 | អាវុធបច្ចុប្បន្ន៖ **{w}**")

@bot.command(name="gamble")
async def gamble(ctx, amount: str):
    user = get_user(ctx.author.id)
    if amount.lower() == "all": bet = user["cash"]
    else:
        try: bet = int(amount)
        except ValueError:
            await ctx.send("❌ វាយចំនួនលេខកាក់ ឬ `!gamble all`")
            return
    if bet <= 0 or user["cash"] < bet:
        await ctx.send("❌ កាក់មិនត្រឹមត្រូវ ឬលុយមិនគ្រប់ទេ!")
        return
    if random.choice([True, False]):
        user["cash"] += bet
        await ctx.send(f"🎲 **{ctx.author.name}** សំណាងណាស់! ឈ្នះភ្នាល់បាន **+{bet}** កាក់។")
    else:
        user["cash"] -= bet
        await ctx.send(f"🎲 **{ctx.author.name}** ស៊យហើយ! ចាញ់ភ្នាល់អស់ **-{bet}** កាក់។")

@bot.command(name="marry")
async def marry(ctx, target: discord.Member = None):
    if target is None or target == ctx.author or target.bot:
        await ctx.send("❌ សូម Mention (@) អ្នកលេងផ្សេងឱ្យបានត្រឹមត្រូវ!")
        return
    a_data = get_user(ctx.author.id)
    t_data = get_user(target.id)
    if a_data["spouse"] or t_data["spouse"]:
        await ctx.send("❌ មានម្នាក់កំពុងមានប្តី/ប្រពន្ធរួចហើយមិនអាចការជាន់គ្នាបានទេ!")
        return
    a_data["spouse"] = target.id
    t_data["spouse"] = ctx.author.id
    await ctx.send(f"🎉💍 **{ctx.author.name}** និង **{target.mention}** បានរៀបការជាគូស្នេហ៍ក្នុងហ្គេមហើយ! 🥂")

@bot.command(name="divorce")
async def divorce(ctx):
    user = get_user(ctx.author.id)
    if not user["spouse"]:
        await ctx.send("❌ អ្នកនៅលីវសោះចង់លែងលះជាមួយអ្នកណា? 😂")
        return
    s_data = get_user(user["spouse"])
    user["spouse"] = None
    s_data["spouse"] = None
    await ctx.send(f"💔 **{ctx.author.name}** បានប្រកាសលែងលះ និងត្រឡប់ទៅនៅលីវម្នាក់ឯងវិញហើយ។")

@bot.command(name="ping")
async def ping(ctx):
    await ctx.send(f"🏓 Pong! ល្បឿនឆ្លើយតប៖ {round(bot.latency * 1000)}ms")

# ដាក់ Token របស់ Bot អ្នកនៅទីនេះ
import os
bot.run(os.getenv("DISCORD_TOKEN"))

from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Toka Bot Is Alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ហៅវាឱ្យដំណើរការ
keep_alive()