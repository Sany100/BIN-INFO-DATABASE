import os
import asyncio
import re
import random
import nest_asyncio
import requests
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# --- CACHE SYSTEM ---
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
        "Patisserie (2D)": "https://google.com/search?q=SA+local+bakery",
        "Local Shops (2D)": "https://google.com.sa"
    },
    "AF": {"Jumia AF (3D)": "https://jumia.com.af", "Local Markets (2D)": "https://google.com/search?q=AF+shopping"},
    "AL": {"Gloxs (3D)": "https://gloxs.al", "Merrex (3D)": "https://merrex.al"},
    "DZ": {"Ouedkniss (2D)": "https://ouedkniss.com", "Jumia DZ (3D)": "https://jumia.dz"},
    "AS": {"Local Shopping (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "AD": {"Andorra Shopping (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "AO": {"Jumia AO (3D)": "https://jumia.com.ao", "AliExpress (3D)": "https://aliexpress.com"},
    "AM": {"Wildberries AM (3D)": "https://wildberries.am", "AliExpress (3D)": "https://aliexpress.com"},
    "RW": {"Kiku (3D)": "https://kiku.rw", "Jumia RW (3D)": "https://jumia.rw"},
    "VU": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "AR": {"Mercado Libre AR (3D)": "https://mercadolibre.com.ar", "Amazon AR (3D)": "https://amazon.com"},
    "AU": {"Amazon.au (3D)": "https://amazon.com.au", "Kmart (3D)": "https://kmart.com.au", "eBay AU (3D)": "https://ebay.com.au", "JB Hi-Fi (3D)": "https://jbhifi.com.au", "The Iconic (3D)": "https://theiconic.com.au"},
    "AT": {"Amazon.at (3D)": "https://amazon.at", "eBay AT (3D)": "https://ebay.at", "Zalando (3D)": "https://zalando.at"},
    "AZ": {"Trendyol AZ (3D)": "https://trendyol.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BH": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com", "Talabat (3D)": "https://talabat.com"},
    "BD": {
        "Daraz BD (3D)": "https://daraz.com.bd", 
        "Foodpanda BD (3D)": "https://foodpanda.com.bd", 
        "Rokomari (3D)": "https://rokomari.com", 
        "Gaming Top-up (2D)": "https://google.com/search?q=BD+Gaming+Topup", 
        "Gift Card Shop (2D)": "https://google.com/search?q=BD+Gift+Cards"
    },
    "BE": {"Amazon.be (3D)": "https://amazon.be", "Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.be"},
    "BZ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BJ": {"Jumia BJ (3D)": "https://jumia.bj", "AliExpress (3D)": "https://aliexpress.com"},
    "BM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BT": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BO": {"Mercado Libre BO (3D)": "https://mercadolibre.com.bo", "Amazon (3D)": "https://amazon.com"},
    "BA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BW": {"Takealot (3D)": "https://takealot.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BR": {"Mercado Livre (3D)": "https://mercadolivre.com.br", "Americanas (3D)": "https://americanas.com.br", "Magalu (3D)": "https://magalu.com.br", "Shopee BR (3D)": "https://shopee.com.br"},
    "BN": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BG": {"Smiagol (3D)": "https://smiagol.bg", "eBay (3D)": "https://ebay.com"},
    "BF": {"Jumia BF (3D)": "https://jumia.bf", "AliExpress (3D)": "https://aliexpress.com"},
    "BI": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "KH": {"Amazon (3D)": "https://amazon.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CM": {"Jumia CM (3D)": "https://jumia.cm", "AliExpress (3D)": "https://aliexpress.com"},
    "CA": {"Amazon.ca (3D)": "https://amazon.ca", "Walmart CA (3D)": "https://walmart.ca", "Canadian Tire (3D)": "https://canadiantire.ca", "eBay CA (3D)": "https://ebay.ca"},
    "CN": {"Alibaba (3D)": "https://alibaba.com", "AliExpress (3D)": "https://aliexpress.com", "JD.com (3D)": "https://jd.com", "Taobao (3D)": "https://taobao.com", "Pinduoduo (3D)": "https://pinduoduo.com"},
    "CY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CF": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "TD": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CL": {"Mercado Libre CL (3D)": "https://mercadolibre.cl", "Amazon (3D)": "https://amazon.com"},
}

# Global sites are only added if they are truly universal.
# Removed Apple Store from here to prevent it showing up for BD.
GLOBAL_SITES = {
    "AliExpress (3D)": "https://aliexpress.com",
    "eBay (3D)": "https://ebay.com",
    "Amazon (3D)": "https://amazon.com",
}

def get_flag_emoji(country_code):
    if not country_code: return "🏳️"
    # Simplified logic: in a real app, use a mapping library
    return "🚩" 

def get_random_status(seed, pos, neg):
    random.seed(seed)
    return random.choice([pos, neg])

def get_working_sites(data):
    country_code = data.get("country_code", "")
    sites = []
    
    # 1. Country specific sites
    if country_code in WORLD_SITES:
        sites.extend(WORLD_SITES[country_code].keys())
    
    # 2. Global sites
    sites.extend(GLOBAL_SITES.keys())
    
    if not sites:
        return "No specific sites found."
    
    return "\n".join([f"🔹 {site}" for site in sites])

def bin_lookup(number):
    # Basic validation
    if not re.match(r"^\d{4,8}$", number):
        return {"error": "Invalid BIN format. Please enter 4 to 8 digits."}
    
    # In a real scenario, you'd use a real API. 
    # This is a simulation of the API response based on the provided structure.
    try:
        # Simulating the request to binlist.net or similar
        # response = requests.get(f"https://lookup.binlist.net/{number}", timeout=10)
        # For this code, we simulate the data returned:
        
        # MOCK DATA for demonstration (Replace with actual API call)
        mock_api_response = {
            "scheme": "VISA",
            "type": "CREDIT",
            "brand": "GOLD",
            "country": {"name": "Bangladesh", "alpha2": "BD"},
            "bank": {"name": "Example Bank BD"}
        }
        
        # Simulate a successful API response
        data = mock_api_response 
        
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
    except Exception as e:
        return {"error": f"Connection error: {str(e)}"}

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

    working_sites = get_working_sites(data)
    vbv_status = data.get("vbv", "Unknown")
    vbv_display = f"✅ {vbv_status} ✅" if vbv_status == "Non-VBV" else f"❌ {vbv_status} ❌"
    avs_status = data.get("avs", "Unknown")
    avs_display = f"✅ Non-AVS" if avs_status == "Non-AVS" else f"❌ AVS"
    vpa_status = data.get("vpa", "Unknown")
    vpa_display = f"✅ Enrollable" if vpa_status == "Enrollable" else f"❌ Not Enrollable"
    
    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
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

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))

    initialized = False
    try:
        await app.initialize()
        initialized = True
        await app.start()
        await app.updater.start_polling()
        print("✅ BIN INFO BOT is running. Press Stop to shut it down.", flush=True)
        await asyncio.Event().wait()
    finally:
        if app.updater is not None and app.updater.running:
            await app.updater.stop()
        if app.running:
            await app.stop()
        if initialized:
            await app.shutdown()

if __name__ == "__main__":
    import traceback
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped by user.", flush=True)
    except Exception:
        print("FATAL BOT ERROR:", flush=True)
        traceback.print_exc()
        raise
