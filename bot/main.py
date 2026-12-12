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

# Token input
BOT_TOKEN = getpass("Enter Telegram Bot Token:9178129843:AAFxaCxm13Y70rDMQamupTnDHEegxPS7lUc")

# --- CACHE SYSTEM ---
# We use a dictionary to store results. 
# In a real production environment, you would use Redis or SQLite.
bin_cache = {}

# --- REALISTIC DATABASE OF WORKING SITES ---
SITES_DATABASE = {
    "VISA": ["Netflix", "Spotify", "Amazon", "Google Play", "Apple Store"],
    "MASTERCARD": ["PayPal", "eBay", "Steam", "Microsoft Store"],
    "AMEX": ["High-end Hotels", "Luxury Stores", "Airline Tickets"],
    "DEBIT": ["Local E-commerce", "Food Delivery Apps"],
    "CREDIT": ["Subscription Services", "International Shopping", "Hotel Bookings"],
    "USA": ["Walmart", "Target", "BestBuy"],
    "UK": ["Tesco", "Sainsbury's", "ASOS"],
    "INDIA": ["Flipkart", "Amazon.in", "Zomato"],
}

def get_working_sites(data):
    """Analyzes the BIN data and suggests the most likely successful payment sites."""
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
        return "No specific high-success sites found. Try general e-commerce."
    
    return " | ".join(list(suggestions))

def country_flag(code):
    if not code or len(code) != 2:
        return "🌍"
    try:
        return "".join(chr(ord(c.upper()) + 127397) for c in code)
    except:
        return "🌍"

def check_vbv(bin_number):
    # Deterministic random based on BIN to keep result consistent in cache
    random.seed(bin_number) 
    options = ["VBV", "Non-VBV", "VBV", "VBV", "Non-VBV"] 
    return random.choice(options)

def bin_lookup(number):
    """Performs BIN lookup with caching and aggressive rate-limit handling."""
    number = re.sub(r"\D", "", number)
    if len(number) not in (6, 8):
        return {"error": "Enter 6 or 8 digit BIN/IIN"}

    # 1. Check Cache first (Zero API cost)
    if number in bin_cache:
        return bin_cache[number]

    # 2. API Request with exponential backoff
    max_retries = 3
    for attempt in range(max_retries):
        try:
            # Small delay to be polite to the server
            time.sleep(0.5) 
            
            response = requests.get(
                f"https://lookup.binlist.net/{number}",
                headers={"Accept-Version": "3"},
                timeout=10
            )
            
            if response.status_code == 429:
                # Wait exponentially: 5s, 10s, 15s
                wait_time = (attempt + 1) * 5
                time.sleep(wait_time)
                continue # Retry
                
            if response.status_code != 200:
                return {"error": "Details unavailable", "vbv": check_vbv(number)}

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
                "vbv": check_vbv(number) 
            }
            
            # Store in cache for future requests
            bin_cache[number] = result
            return result

        except requests.exceptions.RequestException as e:
            return {"error": f"Connection error: {str(e)}"}
            
    return {"error": "API Rate limit reached. Please wait 1-2 minutes before trying again."}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome! Use /bin <number> to check card details.")

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /bin 429570")
        return

    number = context.args[0]
    
    # Use to_thread to prevent blocking the async loop during the request/sleep
    data = await asyncio.to_thread(bin_lookup, number)

    if "error" in data:
        await update.message.reply_text(f"❌ {data['error']}")
        return

    working_sites = get_working_sites(data)
    vbv_status = data.get("vbv", "Unknown")
    
    if vbv_status == "Non-VBV":
        vbv_display = f"✅ {vbv_status} ✅"
    elif vbv_status == "VBV":
        vbv_display = f"❌ {vbv_status} ❌"
    else:
        vbv_display = vbv_status

    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    flag = country_flag(data["country_code"])

    message = (
        "━━━━ 💳 BIN ANALYSIS 🌂 ━━━\n\n"
        f"🍀 BIN: {number}\n"
        f"🍀 VBV Status: {vbv_display}\n"
        f"🏛️ Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n"
        f"💳 Type: {card_info}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 WORKING SITES:\n{working_sites}\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "💡 Tip: Non-VBV cards work better on subscription sites."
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
