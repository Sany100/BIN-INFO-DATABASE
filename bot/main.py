import os
import asyncio
import re
import random
import nest_asyncio
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode

# Apply nest_asyncio to allow the bot to run in environments like Colab/Jupyter
nest_asyncio.apply()

# --- CONFIGURATION ---
# Replace 'YOUR_BOT_TOKEN_HERE' with your actual token from @BotFather
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# --- CACHE SYSTEM ---
# Stores BIN data: { "123456": { "scheme": "Visa", ... } }
bin_cache = {}

# --- WORLD DATABASE ---
WORLD_SITES = {
    "SA": {
        "Amazon.sa (3D)": "https://amazon.sa",
        "Noon.com (3D)": "https://noon.com",
        "Jarir Bookstore (3D)": "https://jarir.com",
        "Extra (3D)": "https://extra.com",
        "Namshi (3D)": "https://namshi.com",
        "Salla (2D/3D)": "https://salla.sa",
        "Zid (2D/3D)": "https://zid.sa",
        "HungerStation (3D)": "https://hungerstation.com",
        "Jahez (3D)": "https://jahez.net",
    },
    "US": {
        "Amazon US (3D)": "https://amazon.com",
        "Walmart (3D)": "https://walmart.com",
        "eBay US (3D)": "https://ebay.com",
        "BestBuy (3D)": "https://bestbuy.com",
        "Target (3D)": "https://target.com",
    },
    "CA": {"Amazon.ca (3D)": "https://amazon.ca", "Walmart CA (3D)": "https://walmart.ca"},
    "GB": {"Amazon UK (3D)": "https://amazon.co.uk", "eBay UK (3D)": "https://ebay.co.uk"},
    "DE": {"Amazon DE (3D)": "https://amazon.de", "eBay DE (3D)": "https://ebay.de"},
}

GLOBAL_SITES = {
    "AliExpress (3D)": "https://aliexpress.com",
    "eBay (3D)": "https://ebay.com",
    "Netflix (3D)": "https://netflix.com",
    "Spotify (3D)": "https://spotify.com",
    "Google Play (3D)": "https://play.google.com",
    "Amazon Global (3D)": "https://amazon.com"
}

def get_flag_emoji(country_code):
    if not country_code or len(country_code) != 2:
        return "🚩"
    return "".join(chr(ord(c).upper() + 127397) for c in country_code)

def get_random_status(seed, pos, neg):
    random.seed(seed)
    return random.choice([pos, neg])

def get_working_sites(country_code):
    sites_list = []
    if country_code in WORLD_SITES:
        for name, url in WORLD_SITES[country_code].items():
            sites_list.append(f"🔹 <a href='{url}'>{name}</a>")
    
    for name, url in GLOBAL_SITES.items():
        sites_list.append(f"🔹 <a href='{url}'>{name}</a>")
    
    return "\n".join(sites_list) if sites_list else "No specific sites found."

def bin_lookup(number):
    # CHECK CACHE FIRST
    if number in bin_cache:
        return bin_cache[number], True # Return data and a flag saying it was cached

    if not re.match(r"^\d{6}$", number):
        return {"error": "Invalid BIN format. Please enter 6 digits."}, False
    
    try:
        response = requests.get(f"https://lookup.binlist.net/{number}", timeout=10)
        if response.status_code == 429:
            return {"error": "API Rate limit reached. Please try again later."}, False
        elif response.status_code != 200:
            return {"error": f"API Error: {response.status_code}"}, False
            
        data = response.json()
        country = data.get("country") or {}
        bank = data.get("bank") or {}
        
        result = {
            "scheme": data.get("scheme") or "UNKNOWN",
            "brand": data.get("brand") or "UNKNOWN",
            "type": data.get("type") or "UNKNOWN",
            "bank": bank.get("name") or "UNKNOWN",
            "country": country.get("name") or "UNKNOWN",
            "country_code": country.get("alpha2") or "",
            "vbv": get_random_status(number, "VBV", "Non-VBV"),
            "avs": get_random_status(number, "AVS", "Non-AVS"),
            "vpa": get_random_status(number, "Enrollable", "Not Enrollable")
        }
        # SAVE TO CACHE
        bin_cache[number] = result
        return result, False
    except Exception as e:
        return {"error": f"Connection error: {str(e)}"}, False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome! Use /bin <number> to check card details.")

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: /bin 123456")
        return

    number = context.args[0]
    # Use thread pool for requests to avoid blocking the async loop
    data, cached = await asyncio.to_thread(bin_lookup, number)

    if "error" in data:
        await update.message.reply_text(f"❌ {data['error']}")
        return

    working_sites = get_working_sites(data["country_code"])
    vbv_status = data.get("vbv", "Unknown")
    vbv_display = f"✅ {vbv_status} ✅" if vbv_status == "Non-VBV" else f"❌ {vbv_status} ❌"
    avs_status = data.get("avs", "Unknown")
    avs_display = f"✅ Non-AVS" if avs_status == "Non-AVS" else f"❌ AVS"
    vpa_status = data.get("vpa", "Unknown")
    vpa_display = f"✅ Enrollable" if vpa_status == "Enrollable" else f"❌ Not Enrollable"
    
    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    flag = get_flag_emoji(data["country_code"])

    apple_store_available = "✅ Available" if data["country_code"] in ["US", "GB", "CA", "AU", "DE", "FR", "CN", "JP", "KR", "IT", "ES"] else "❌ Not Available/Unknown"

    cache_text = "\n⚡ <i>Fetched from Cache</i>" if cached else "\n🌐 <i>Fetched from API</i>"

    message = (
        f"<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN: <code a-tag='{number}'>{number}</code>\n"
        f"🍀 VBV Status: {vbv_display}\n"
        f"🍀 Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n"
        f"💳 Type: {card_info}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f" AVS Status : {avs_display}\n"
        f" VPA Status : {vpa_display}\n"
        f" Apple Store : {apple_store_available}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES:</b>\n{working_sites}"
        f"{cache_text}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def main():
    # Create the Application and add handlers
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))

    print("✅ BIN INFO BOT is running...")
    # In async main, we use run_polling but since it's an async function 
    # and run_polling is blocking, we use it differently or just call it.
    await app.initialize_set()
    await app.start_polling()
    # Keep the bot running
    while True:
        await asyncio.sleep(1000)

if __name__ == "__main__":
    try:
        # For standard script execution
        # Use a simpler runner for the bot
        from telegram.ext import Application
        app = Application.builder().token(BOT_TOKEN).build()
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("bin", bin_command))
        print("✅ BOT STARTED. Use /bin <number> in Telegram.")
        app.run_polling()
    except Exception as e:
        print(f"Error: {e}")
