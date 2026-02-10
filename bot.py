import asyncio
import aiohttp
from bs4 import BeautifulSoup
from telegram import Bot
import os

# ===================== НАЛАШТУВАННЯ ===================== #
TG_TOKEN = os.environ.get("TG_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
URL = "https://warszawa.pasport.org.ua/solutions/e-queue"
CHECK_INTERVAL = 60 * 5  # перевірка раз у 5 хвилин

bot = Bot(token=TG_TOKEN)

async def fetch_html(session):
    async with session.get(URL, timeout=30) as resp:
        return await resp.text()

def is_date_option(html):
    """
    Перевіряємо наявність можливості вибору дати.
    """
    soup = BeautifulSoup(html, "html.parser")

    # 1) Кнопка з текстом
    btn = soup.find("button", string=lambda t: t and "wybierz dat" in t.lower())
    if btn:
        return True

    # 2) Текст на сторінці
    text = soup.get_text(separator=" ").lower()
    if "wybierz dat" in text:
        return True

    # 3) Поле календаря
    if soup.find("input", {"type": "date"}):
        return True

    return False

async def notify(msg):
    await bot.send_message(chat_id=CHAT_ID, text=msg)

async def check_loop():
    async with aiohttp.ClientSession() as session:
        last_state = False

        while True:
            try:
                html = await fetch_html(session)
                available = is_date_option(html)

                if available and not last_state:
                    await notify("🗓️ З’явилась можливість вибрати дату на e-queue!")
                    last_state = True

                if not available and last_state:
                    last_state = False

            except Exception as e:
                print("ERROR", e)

            await asyncio.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    asyncio.run(check_loop())
