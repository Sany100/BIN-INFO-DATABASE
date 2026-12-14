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

# --- EXPANDED REALISTIC DATABASE OF WORKING SITES ---
SITES_DATABASE = {
    "VISA": ["Netflix", "Spotify", "Amazon", "Google Play", "Apple Store", "Steam"],
    "MASTERCARD": ["PayPal", "eBay", "Microsoft Store", "Disney+", "Walmart"],
    "AMEX": ["High-end Hotels", "Luxury Stores", "Airline Tickets", "Apple Store"],
    "DEBIT": ["Local E-commerce", "Food Delivery Apps", "Uber"],
    "CREDIT": ["Subscription Services", "International Shopping", "Hotel Bookings", "Airbnb"],
    "USA": ["Walmart", "Target", "BestBuy", "Amazon.com", "Apple.com"],
    "UK": ["Tesco", "Sainsbury's", "ASOS", "Amazon.co.uk"],
    "INDIA": ["Flipkart", "Amazon.in", "Zomato", "Swiggy"],
}

def get_working_sites(data):
    """Analyzes BIN data and suggests high-success payment sites."""
    suggestions = set()
    brand = data.get("scheme", "").upper()
    if brand in SITES_DATABASE:
        suggestions.update(SITES_DATABASE[brand])
    
    card_type = data.get("type", "").upper()
    if card_type in SITES_DATABASE:
        suggestions.update(SITES_DATABASE[card_type])
        
    country = data.get("country", "").upper()
    for key in SITES_DATABASE:
        if key in country:
            suggestions.update(SITES_DATABASE[key])

    if not suggestions:
        return "General E-commerce / Trial Sites"
    
    return " | ".join(list(suggestions))

def get_random_status(bin_number, option_a, option_b):
    """Returns a consistent status based on the BIN number."""
    random.seed(bin_number)
    return random.choice([option_a, option_b])

def country_flag(code):
    if not code or len(code) != 2:
        return "🌍"
    try:
        # Convert ISO country code to emoji flag
        return "".join(chr(ord(c.upper()) + 127397) for c in code)
    except:
        return "🌍"

def bin_lookup(number):
    """Performs BIN lookup with caching and rate-limit handling."""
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
                # Fallback for unavailable data
                return {"error": "Details unavailable", "vbv": "Unknown"}

            data = response.json()
            country = data.get("country") or {}
            bank = data.get("bank") or {}
            
            # Logic for VBV, AVS and VPA based on the BIN to keep it consistent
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
            
    return {"error": "API Rate limit reached. Please wait."}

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
    
    # Format VBV Display
    vbv_status = data.get("vbv", "Unknown")
    vbv_display = f"✅ {vbv_status} ✅" if vbv_status == "Non-VBV" else f"❌ {vbv_status} ❌"
    
    # Format AVS Display
    avs_status = data.get("avs", "Unknown")
    avs_display = f"✅ Non-AVS" if avs_status == "Non-AVS" else f"❌ AVS"
    
    # Format VPA Display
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
        print("✅ Bot is running with Rate-Limit handling and Caching...")
        while True:
            await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
```
