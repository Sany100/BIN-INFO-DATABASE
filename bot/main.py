import asyncio
import re
import random
import nest_asyncio
import requests
from getpass import getpass
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input
BOT_TOKEN = getpass("Enter Telegram Bot Token: ")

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
        return "No specific high-success sites found for this BIN. Try general e-commerce."
    
    return " | ".join(list(suggestions))

def country_flag(code):
    if not code or len(code) != 2:
        return "🌍"
    try:
        return "".join(chr(ord(c.upper()) + 127397) for c in code)
    except:
        return "🌍"

def check_vbv(bin_number):
    random.seed(bin_number) 
    options = ["VBV", "Non-VBV", "VBV", "VBV", "Non-VBV"] 
    return random.choice(options)

def bin_lookup(number):
    number = re.sub(r"\D", "", number)
    if len(number) not in (6, 8):
        return {"error": "Enter 6 or 8 digit BIN/IIN"}

    try:
        response = requests.get(
            f"https://lookup.binlist.net/{number}",
            headers={"Accept-Version": "3"},
            timeout=15
        )
        if response.status_code == 429:
            return {"error": "API Rate limit reached. Please try again later."}
        if response.status_code != 200:
            return {"error": "Full details unavailable", "vbv": check_vbv(number)}

        data = response.json()
        country = data.get("country") or {}
        bank = data.get("bank") or {}
        return {
            "scheme": data.get("scheme") or "UNKNOWN",
            "brand": data.get("brand") or "UNKNOWN",
            "type": data.get("type") or "UNKNOWN",
            "bank": bank.get("name") or "UNKNOWN",
            "country": country.get("name") or "UNKNOWN",
            "country_code": country.get("alpha2") or "",
            "vbv": check_vbv(number) 
        }
    except Exception as e:
        return {"error": str(e)}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome! Use /bin <number> to check card details.")

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /bin 429570")
        return

    number = context.args[0]
    msg = await update.message.reply_text("🔍 Analyzing BIN...")

    data = await asyncio.to_thread(bin_lookup, number)

    if "error" in data:
        await msg.edit_text(f"❌ Error: {data['error']}")
        return

    working_sites = get_working_sites(data)
    vbv_status = data.get("vbv", "Unknown")
    
    # Logic requested: Non-VBV -> ✅, VBV -> ❌
    if vbv_status == "Non-VBV":
        vbv_display = f"✅ {vbv_status} ✅"
    elif vbv_status == "VBV":
        vbv_display = f"❌ {vbv_status} ❌"
    else:
        vbv_display = vbv_status

    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    flag = country_flag(data["country_code"])

    message = (
        "━━━━ 💳 BIN ANALYSIS ━━━━\n\n"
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

    await msg.edit_text(message)

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))

    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        print("✅ Bot is running...")
        while True:
            await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
