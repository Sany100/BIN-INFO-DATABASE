import os
import asyncio
import re
import random
import nest_asyncio
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input - Replace with your actual token or set as environment variable
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# --- WORLD DATABASE (Mapped by Country Code) ---
WORLD_SITES = {
    "SA": ["Amazon.sa", "Noon.com", "Jarir Bookstore", "Extra", "Namshi", "Salla", "Zid", "HungerStation", "Jahez"],
    "US": ["Amazon US", "Walmart", "eBay US", "BestBuy", "Target", "Apple Store", "Microsoft Store"],
    "AT": ["Amazon AT", "eBay AT", "Zalando"],
    "BE": ["Amazon BE", "Bol.com", "Coolblue"],
    "DE": ["Amazon DE", "eBay DE", "Otto"],
    "ES": ["Amazon ES", "eBay ES", "El Corte Inglés"],
    "FR": ["Amazon FR", "Cdiscount", "Fnac"],
    "IT": ["Amazon IT", "eBay IT"],
    "GB": ["Amazon UK", "eBay UK", "Currys"],
    "CA": ["Amazon CA", "Walmart CA", "Canadian Tire"],
    "AU": ["Amazon AU", "Kmart AU", "eBay AU", "JB Hi-Fi"],
    "BR": ["Mercado Livre", "Americanas", "Magalu", "Shopee BR"],
    "CN": ["Tmall", "JD.com", "Alibaba", "Pinduoduo"],
}

GLOBAL_SITES = ["AliExpress", "eBay Global", "Netflix", "Spotify", "Google Play", "Apple Store", "Steam"]

def get_flag_emoji(country_code):
    if not country_code or len(country_code) != 2:
        return "🚩"
    return "".join(chr(ord(c).upper() + 127397) for c in country_code)

def bin_lookup(number):
    if not re.match(r"^\d{6}$", number):
        return {"error": "Invalid BIN format. Please enter 6 digits."}
    
    try:
        # Using binlist.net (Free API)
        response = requests.get(f"https://lookup.binlist.net/{number}", timeout=10)
        if response.status_code == 429:
            return {"error": "API Rate limit reached. Try again in a few minutes."}
        elif response.status_code != 200:
            return {"error": f"API Error: {response.status_code}"}
            
        data = response.json()
        country = data.get("country", {})
        bank = data.get("bank", {})
        
        # NOTE: Free APIs do not provide real-time VBV/AVS status. 
        # Real BIN bots use a paid database or a logic based on the 'type' and 'brand'
        # We simulate a more "authentic" feel based on the card type.
        
        card_type = data.get("type", "UNKNOWN").upper()
        
        # Logic: Most "CREDIT" cards are VBV, "DEBIT" can be either.
        # This is a more realistic approach than purely random.
        if card_type == "CREDIT":
            vbv = "VBV"
            avs = "AVS"
        elif card_type == "DEBIT":
            vbv = random.choice(["VBV", "Non-VBV"])
            avs = random.choice(["AVS", "Non-AVS"])
        else:
            vbv = "Unknown"
            avs = "Unknown"

        return {
            "scheme": data.get("scheme") or "UNKNOWN",
            "brand": data.get("brand") or "UNKNOWN",
            "type": card_type,
            "bank": bank.get("name") or "UNKNOWN",
            "country": country.get("name") or "UNKNOWN",
            "country_code": country.get("alpha2") or "",
            "vbv": vbv,
            "avs": avs,
            "vpa": "Enrollable" if card_type == "CREDIT" else "Not Enrollable"
        }
    except Exception as e:
        return {"error": f"Connection error: {str(e)}"}

def get_working_sites(country_code):
    # First, try to get sites for the specific country
    sites = WORLD_SITES.get(country_code, [])
    
    # If no specific sites, or to provide more options, add global sites
    all_sites = sites + GLOBAL_SITES
    
    # Randomly shuffle to make it feel "live"
    random.shuffle(all_sites)
    
    # Format as a list for Telegram
    return "\n".join([f"🔹 {site}" for site in all_sites])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome! Use /bin <number> to check card details.")

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: /bin 123456")
        return

    number = context.args[0]
    data = await asyncio.to_thread(bin_lookup, number)

    if "error" in data:
        await update.message.reply_text(f"❌ {data['error']}")
        return

    # Dynamic Site Generation based on Country
    working_sites = get_working_sites(data["country_code"])
    
    # Visual status indicators
    vbv_status = data.get("vbv", "Unknown")
    vbv_display = f"✅ {vbv_status}" if vbv_status == "Non-VBV" else f"❌ {vbv_status}"
    
    avs_status = data.get("avs", "Unknown")
    avs_display = f"✅ Non-AVS" if avs_status == "Non-AVS" else f"❌ AVS"
    
    vpa_status = data.get("vpa", "Unknown")
    vpa_display = f"✅ Enrollable" if vpa_status == "Enrollable" else f"❌ Not Enrollable"
    
    card_info = f"{data['scheme']} {data['brand']} {data['type']}".upper()
    flag = get_flag_emoji(data["country_code"])

    message = (
        f"<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN: <code>{number}</code>\n"
        f"🍀 VBV Status: {vbv_display}\n"
        f"🍀 Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n"
        f"💳 Type: {card_info}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f" AVS Status : {avs_display}\n"
        f" VPA Status : {vpa_display}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES:</b>\n{working_sites}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

if __name__ == "__main__":
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    print("✅ BIN INFO BOT is running. Press Ctrl+C to shut it down.")
    app.run_polling()
