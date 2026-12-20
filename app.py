import asyncio
import threading
import os
from flask import Flask
import requests
from sorosh import Robot

TOKEN = "71789339:81NFjEGO7-NYiNu8wDQcHqN1LHN6yPZ9a6Q"

bot = Robot(TOKEN, show_progress=True)

CITIES = {
    "تهران": (35.6892, 51.3890),
    "مشهد": (36.2605, 59.6168),
    "اصفهان": (32.6546, 51.6680),
    "شیراز": (29.5918, 52.5837),
    "تبریز": (38.0962, 46.2738),
    "کرج": (35.8400, 50.9391),
    "اهواز": (31.3183, 48.6706),
    "قم": (34.6401, 50.8764),
}

def get_weather(city):
    if city not in CITIES:
        return "شهر " + city + " رو نمی‌شناسم. شهرهای موجود: " + "، ".join(CITIES.keys())
    lat, lon = CITIES[city]
    url = (
        "https://api.open-meteo.com/v1/forecast?"
        "latitude=" + str(lat) + "&longitude=" + str(lon) +
        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        "&timezone=auto"
    )
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        cur = data["current"]
        return (
            "هوای " + city + "\n"
            "دما: " + str(cur["temperature_2m"]) + " درجه\n"
            "رطوبت: " + str(cur["relative_humidity_2m"]) + " درصد\n"
            "باد: " + str(cur["wind_speed_10m"]) + " کیلومتر بر ساعت"
        )
    except Exception as e:
        return "خطا در دریافت هوا: " + str(e)

@bot.on_message()
async def handle(bot, message):
    if message.text:
        city = message.text.strip()
        await message.reply(get_weather(city))

async def run_bot():
    await bot.run()

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running"

@app.route('/health')
def health():
    return "OK"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    asyncio.run(run_bot())
