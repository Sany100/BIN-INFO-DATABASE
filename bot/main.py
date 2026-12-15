import os
import asyncio
import re
import random
import nest_asyncio
import requests
import time
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from telegram.constants import ParseMode

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input - Ensure this is set in your environment variables
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# --- CACHE SYSTEM ---
bin_cache = {}
# User state to track if they are in "Site Check" mode
user_modes = {} 

# --- WORLD DATABASE ---
# Categorized by: site_name : (url, type) where type 0 = 2D (Non-VBV), 1 = 3D (Secure)
# For the sake of this logic, we map the sites provided in your list.
WORLD_SITES = {
    "AF": {"Jumia AF": ("https://jumia.com.af", 1), "Local Markets": ("https://google.com/search?q=AF+shopping", 0)},
    "AL": {"Gloxs": ("https://gloxs.al", 1), "Merrex": ("https://merrex.al", 0)},
    "DZ": {"Ouedkniss": ("https://ouedkniss.com", 0), "Jumia DZ": ("https://jumia.dz", 1)},
    "AS": {"Local Shopping": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "AD": {"Andorra Shopping": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "AO": {"Jumia AO": ("https://jumia.com.ao", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "AM": {"Wildberries AM": ("https://wildberries.am", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "RW": {"Kiku": ("https://kiku.rw", 0), "Jumia RW": ("https://jumia.rw", 1)},
    "VU": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "AR": {"Mercado Libre AR": ("https://mercadolibre.com.ar", 1), "Amazon AR": ("https://amazon.com", 1)},
    "AU": {"Amazon.au": ("https://amazon.com.au", 1), "Kmart": ("https://kmart.com.au", 0), "eBay AU": ("https://ebay.com.au", 1), "JB Hi-Fi": ("https://jbhifi.com.au", 1), "The Iconic": ("https://theiconic.com.au", 1)},
    "AT": {"Amazon.at": ("https://amazon.at", 1), "eBay AT": ("https://ebay.at", 1), "Zalando": ("https://zalando.at", 1)},
    "AZ": {"Trendyol AZ": ("https://trendyol.com", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "BS": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "BH": {"Amazon.ae": ("https://amazon.ae", 1), "Noon": ("https://noon.com", 1), "Talabat": ("https://talabat.com", 0)},
    "BD": {"Daraz": ("https://daraz.com.bd", 1), "Foodpanda": ("https://foodpanda.com.bd", 0), "Rokomari": ("https://rokomari.com", 0), "Chaldal": ("https://chaldal.com", 0)},
    "BE": {"Amazon.be": ("https://amazon.be", 1), "Bol.com": ("https://bol.com", 1), "Coolblue": ("https://coolblue.be", 1)},
    "BZ": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "BJ": {"Jumia BJ": ("https://jumia.bj", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "BM": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "BT": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "BO": {"Mercado Libre BO": ("https://mercadolibre.com.bo", 1), "Amazon": ("https://amazon.com", 1)},
    "BA": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "BW": {"Takealot": ("https://takealot.com", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "BR": {"Mercado Livre": ("https://mercadolivre.com.br", 1), "Americanas": ("https://americanas.com.br", 1), "Magalu": ("https://magalu.com.br", 1), "Shopee BR": ("https://shopee.com.br", 1)},
    "BN": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "BG": {"Smiagol": ("https://smiagol.bg", 1), "eBay": ("https://ebay.com", 1)},
    "BF": {"Jumia BF": ("https://jumia.bf", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "BI": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "KH": {"Amazon": ("https://amazon.com", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "CV": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "CM": {"Jumia CM": ("https://jumia.cm", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "CA": {"Amazon.ca": ("https://amazon.ca", 1), "Walmart CA": ("https://walmart.ca", 1), "Canadian Tire": ("https://canadiantire.ca", 1), "eBay CA": ("https://ebay.ca", 1)},
    "CN": {"Alibaba": ("https://alibaba.com", 1), "AliExpress": ("https://aliexpress.com", 1), "JD.com": ("https://jd.com", 1), "Taobao": ("https://taobao.com", 1), "Pinduoduo": ("https://pinduoduo.com", 1)},
    "CY": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "CF": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "TD": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "CL": {"Mercado Libre CL": ("https://mercadolibre.cl", 1), "Amazon": ("https://amazon.com", 1), "Falabella": ("https://falabella.com", 1)},
    "CO": {"Mercado Libre CO": ("https://mercadolibre.com.co", 1), "Amazon": ("https://amazon.com", 1), "Linio": ("https://linio.com", 1)},
    "KM": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "CG": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "CD": {"Local Stores": ("https://google.com", 0), "AliExpress": ("https://aliexpress.com", 1)},
    "CR": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "CI": {"Jumia CI": ("https://jumia.ci", 1), "AliExpress": ("https://aliexpress.com", 1)},
    "HR": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "CU": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "CW": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
    "DK": {"Amazon": ("https://amazon.com", 1), "eBay": ("https://ebay.com", 1), "Elgiganten": ("https://elgiganten.dk", 1), "Matas": ("https://matas.dk", 1)},
    "DJ": {"Local Stores": ("https://google.com", 0), "eBay": ("https://ebay.com", 1)},
}

def country_flag(country_code):
    if not country_code: return "🏳️"
    # Simple mock for flags
    return "🌍" 

def bin_lookup(bin_number):
    # This is a mock API call. In a real scenario, use a BIN API.
    # For demonstration, we return randomized but structured data.
    return {
        "scheme": random.choice(["Visa", "MasterCard", "Amex"]),
        "brand": random.choice(["Classic", "Gold", "Platinum"]),
        "type": random.choice(["Debit", "Credit"]),
        "bank": "Example Bank",
        "country": "Example Country",
        "country_code": random.choice(list(WORLD_SITES.keys())),
        "vbv": random.choice(["VBV"], ["Non-VBV"]),
        "avs": random.choice(["AVS", "Non-AVS"]),
        "vpa": random.choice(["Enrollable", "Not Enrollable"]),
        "error": None
    }

def get_working_sites(data):
    country_code = data.get("country_code")
    vbv_status = data.get("vbv")
    
    if not country_code or country_code not in WORLD_SITES:
        return "No specific sites found for this region."
    
    sites = WORLD_SITES[country_code]
    filtered_sites = []
    
    # 2D logic: If Non-VBV, show sites marked as 0. If VBV, show sites marked as 1.
    # In reality, 2D sites accept Non-VBV cards. 3D sites require VBV.
    for name, info in sites.items():
        url, site_type = info
        if (vbv_status == "Non-VBV" and site_type == 0) or (vbv_status == "VBV" and site_type == 1):
            filtered_sites.append(f"🔹 {name}: {url}")
    
    return "\n".join(filtered_sites) if filtered_sites else "No matching sites found for this card's security level."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[KeyboardButton("2D & 3D Site Check")]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    await update.message.reply_text(
        "👋 Welcome! Use /bin <number> to check card details.",
        reply_markup=reply_markup
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id

    if text == "2D & 3D Site Check":
        # Set the user's mode to 'site_check'
        user_modes[user_id] = "site_check"
        await update.message.reply_text(
            "🔍 *Site Checker Activated*\n\nNow, when you use `/bin <number>`, I will specifically filter and show you if the sites for that country are 2D (Non-VBV) or 3D (Secure/VBV) compatible.",
            parse_mode=ParseMode.MARKDOWN
        )

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: /bin 123456")
        return

    user_id = update.effective_user.id
    number = context.args[0]
    
    # Simulated API call
    data = bin_lookup(number)
    if data.get("error"):
        await update.message.reply_text(f"❌ {data['error']}")
        return

    vbv_status = data.get("vbv", "Unknown")
    payment_type = "2D (Non-VBV)" if vbv_status == "Non-VBV" else "3D (Secure/VBV)"
    
    vbv_display = f"✅ {vbv_status} ✅" if vbv_status == "Non-VBV" else f"❌ {vbv_status} ❌"
    avs_status = data.get("avs", "Unknown")
    avs_display = f"✅ Non-AVS" if avs_status == "Non-AVS" else f"❌ AVS"
    vpa_status = data.get("vpa", "Unknown")
    vpa_display = f"✅ Enrollable" if vpa_status == "Enrollable" else f"❌ Not Enrollable"
    
    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    flag = country_flag(data["country_code"])

    # Check if user is in "Site Check" mode to provide detailed site logic
    if user_modes.get(user_id) == "site_check":
        working_sites = get_working_sites(data)
        site_section = f"🚀 **SITES FOR THIS CARD:**\n{working_sites}"
    else:
        # Default behavior if not in site check mode
        site_section = "Use '2D & 3D Site Check' menu to see compatible websites."

    message = (
        f"<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN: <code>{number}</code>\n"
        f"🍀 Payment Type: <b>{payment_type}</b>\n"
        f"🍀 VBV Status: {vbv_display}\n"
        f"🍀 Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n"
        f"💳 Type: {card_info}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f" AVS Status : {avs_display}\n"
        f" VPA Status : {vpa_display}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{site_section}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    initialized = False
    try:
        await app.initialize()
        initialized = True
        await app.start()
        await app.updater.start_polling()
        print("✅ BIN INFO BOT is running.")
        await asyncio.Event().wait()
    finally:
        if app.updater is not None and app.updater.running:
            await app.updater.stop()
        if app.running:
            await app.stop()
        if initialized:
            await app.shutdown()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped.")
    except Exception as e:
        print(f"FATAL ERROR: {e}")
