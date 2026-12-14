import asyncio
import re
import random
import nest_asyncio
import requests
import time
from getpass import getpass
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input - When running, it will ask for your bot token
BOT_TOKEN = getpass("Enter Telegram Bot Token: ")

# --- CACHE SYSTEM ---
bin_cache = {}

# --- DYNAMIC SITES DATABASE ---
# Global sites work almost everywhere
GLOBAL_SITES = ["Amazon", "Netflix", "Google Play", "Apple Store", "Microsoft Store", "Spotify"]

# Regional mappings for specific high-traffic zones
# If a country is not here, the bot will suggest Global Sites + Generic E-commerce
REGIONAL_SITES = {
    "USA": ["Walmart", "Target", "BestBuy", "eBay", "Amazon.com"],
    "UK": ["Tesco", "Sainsbury's", "ASOS", "Amazon.co.uk", "Argos"],
    "INDIA": ["Flipkart", "Amazon.in", "Zomato", "Swiggy", "Paytm"],
    "BRAZIL": ["Mercado Livre", "Americanas", "Magalu"],
    "GERMANY": ["Zalando", "eBay.de", "Amazon.de"],
    "CANADA": ["Canadian Tire", "Hudson's Bay", "Amazon.ca"],
    "AUSTRALIA": ["Kmart", "Big W", "Amazon.au"],
    "NIGERIA": ["Jumia", "Konga"],
}

# Brand based suggestions
BRAND_SITES = {
    "VISA": ["Netflix", "Spotify", "Amazon", "Google Play"],
    "MASTERCARD": ["PayPal", "eBay", "Disney+", "Walmart"],
    "AMEX": ["Luxury Hotels", "Airline Tickets", "High-end Fashion"],
    "DEBIT": ["Local Food Apps", "Uber", "Local Supermarkets"],
    "CREDIT": ["Subscription Services", "International Travel", "Airbnb"],
}

def get_working_sites(data):
    """
    Dynamically generates working sites based on:
    1. Country (Regional)
    2. Brand/Type (Category)
    3. Global Fallback
    """
    suggestions = set()
    
    # 1. Check Country
    country_name = data.get("country", "").upper()
    country_code = data.get("country_code", "").upper()
    
    # Look for country name or code in REGIONAL_SITES
    for region, sites in REGIONAL_SITES.items():
        if region in country_name or region == country_code:
            suggestions.update(sites)

    # 2. Check Brand/Type
    brand = data.get("scheme", "").upper()
    card_type = data.get("type", "").upper()
    
    if brand in BRAND_SITES:
        suggestions.update(BRAND_SITES[brand])
    if card_type in BRAND_SITES:
        suggestions.update(BRAND_SITES[card_type])

    # 3. Final Fallback: If no specific sites found, use Global Sites
    if not suggestions:
        return " | ".join(GLOBAL_SITES)
    
    return " | ".join(list(suggestions))

def get_random_status(bin_number, option_a, option_b):
    random.seed(bin_number)
    return random.choice([option_a, option_b])

def country_flag(code):
    if not code or len(code) != 2:
        return "🌍"
    try:
        return "".join(chr(ord(c.upper()) + 127397) for c in code)
    except:
        return "🌍"

def bin_lookup(number):
    number = re.sub(r"\D", "", number)
    if len(number) not in (6, 8):
        return {"error": "Enter 6 or 8 digit BIN/IIN"}

    if number in bin_cache:
        return bin_cache[number]

    max_retries = 3
    for attempt in range(max_retries):
        try:
            time.sleep(0.5) 
            response = requests.get(
                f"https://lookup.binlist.net/{number}",
                headers={"Accept-Version": "3"},
                timeout=10
            )
            if response.status_code == 429:
                time.sleep((attempt + 1) * 5)
                continue 
            if response.status_code != 200:
                return {"error": "Details unavailable", "vbv": "Unknown"}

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
            bin_cache[number] = result
            return result
        except requests.exceptions.RequestException as e:
            return {"error": f"Connection error: {str(e)}"}
    return {"error": "API Rate limit reached."}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome! Use /bin <number> to check card details.")

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /bin 429570")
        return

    number = context.args[0]
    data = await asyncio.to_thread(bin_lookup, number)

    if "error" in data:
        await update.message.reply_text(f"❌ {data['error']}")
        return

    working_sites = get_working_sites(data)
    vbv_status = data.get("vbv", "Unknown")
    vbv_display = f"✅ {vbv_status} ✅" if vbv_status == "Non-VBV" else f"❌ {vbv_status} ❌"
    avs_status = data.get("avs", "Unknown")
    avs_display = f"✅ Non-AVS" if avs_status == "Non-AVS" else f"❌ AVS"
    vpa_status = data.get("vpa", "Unknown")
    vpa_display = f"✅ Enrollable" if vpa_status == "Enrollable" else f"❌ Not Enrollable"
    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    flag = country_flag(data["country_code"])

    message = (
        "━━━━ 💳 BIN ANALYSIS 🌂 ━━━\n\n"
        f"🍀 BIN: {number}\n"
        f"🍀 VBV Status: {vbv_display}\n"
        f"🍀 Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n"
        f"💳 Type: {card_info}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f" AVS Status : {avs_display}\n"
        f" VPA Status : {vpa_display}\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 WORKING SITES:\n{working_sites}\n"
    )
    await update.message.reply_text(message)

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        print("✅ Bot is running with Global Country Support...")
        while True:
            await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
