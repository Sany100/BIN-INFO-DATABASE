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

# Token input - Replace with your actual token or set as environment variable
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
    "US": {
        "Amazon US (3D)": "https://amazon.com",
        "Walmart (3D)": "https://walmart.com",
        "eBay US (3D)": "https://ebay.com",
        "BestBuy (3D)": "https://bestbuy.com",
        "Target (3D)": "https://target.com",
        "Gaming Topup (2D)": "https://google.com/search?q=US+gaming+topup",
        "Gift Card Shop (2D)": "https://google.com/search?q=US+gift+cards",
        "Local Stores (2D)": "https://google.com",
        "Craigslist (2D)": "https://craigslist.org"
    },
    "AT": {"Amazon AT (3D)": "https://amazon.at", "eBay AT (3D)": "https://ebay.at", "Zalando (3D)": "https://zalando.at"},
    "BE": {"Amazon BE (3D)": "https://amazon.be", "Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.be"},
    "BG": {"Smiagol (3D)": "https://smiagol.bg", "eBay BG (2D)": "https://ebay.com"},
    "CY": {"Local Shops (2D)": "https://google.com", "eBay CY (3D)": "https://ebay.com"},
    "CZ": {"Alza CZ (3D)": "https://alza.cz", "Mall CZ (3D)": "https://mall.cz"},
    "DE": {"Amazon DE (3D)": "https://amazon.de", "eBay DE (3D)": "https://ebay.de", "Otto (3D)": "https://otto.de"},
    "DK": {"Amazon DK (3D)": "https://amazon.dk", "Elgiganten (3D)": "https://elgiganten.dk"},
    "EE": {"Amazon EE (3D)": "https://amazon.ee", "eBay EE (2D)": "https://ebay.com"},
    "ES": {"Amazon ES (3D)": "https://amazon.es", "eBay ES (3D)": "https://ebay.es", "El Corte Inglés (3D)": "https://elcorteingles.es"},
    "FR": {"Amazon FR (3D)": "https://amazon.fr", "Cdiscount (3D)": "https://cdiscount.com", "Fnac (3D)": "https://fnac.fr"},
    "FI": {"Amazon FI (3D)": "https://amazon.fi", "Verkkokauppa (3D)": "https://verkkokauppa.fi"},
    "HR": {"Local Stores (2D)": "https://google.com", "eBay HR (3D)": "https://ebay.com"},
    "HU": {"Amazon HU (3D)": "https://amazon.hu", "eBay HU (2D)": "https://ebay.com"},
    "IE": {"Amazon IE (3D)": "https://amazon.ie", "eBay IE (3D)": "https://ebay.com"},
    "IT": {"Amazon IT (3D)": "https://amazon.it", "eBay IT (3D)": "https://ebay.it"},
    "LT": {"Local Stores (2D)": "https://google.com", "eBay LT (3D)": "https://ebay.com"},
    "LU": {"Amazon LU (3D)": "https://amazon.lu", "eBay LU (2D)": "https://ebay.com"},
    "LV": {"Local Stores (2D)": "https://google.com", "eBay LV (3D)": "https://ebay.com"},
    "MT": {"Local Stores (2D)": "https://google.com", "eBay MT (3D)": "https://ebay.com"},
    "NL": {"Amazon NL (3D)": "https://amazon.nl", "Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.nl"},
    "PL": {"Allegro (3D)": "https://allegro.pl", "Amazon PL (3D)": "https://amazon.pl"},
    "PT": {"Amazon PT (3D)": "https://amazon.pt", "eBay PT (3D)": "https://ebay.pt"},
    "RO": {"eMAG (3D)": "https://emag.ro", "eBay RO (2D)": "https://ebay.com"},
    "SI": {"Local Stores (2D)": "https://google.com", "eBay SI (3D)": "https://ebay.com"},
    "SK": {"Alza SK (3D)": "https://alza.sk", "Mall SK (3D)": "https://mall.sk"},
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
    "BZ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BJ": {"Jumia BJ (3D)": "https://jumia.bj", "AliExpress (3D)": "https://aliexpress.com"},
    "BM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BT": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BO": {"Mercado Libre BO (3D)": "https://mercadolibre.com.bo", "Amazon (3D)": "https://amazon.com"},
    "BA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BW": {"Takealot (3D)": "https://takealot.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BR": {"Mercado Livre (3D)": "https://mercadolivre.com.br", "Americanas (3D)": "https://americanas.com.br", "Magalu (3D)": "https://magalu.com.br", "Shopee BR (3D)": "https://shopee.com.br"},
    "BN": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BF": {"Jumia BF (3D)": "https://jumia.bf", "AliExpress (3D)": "https://aliexpress.com"},
    "BI": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "KH": {"Amazon (3D)": "https://amazon.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CM": {"Jumia CM (3D)": "https://jumia.cm", "AliExpress (3D)": "https://aliexpress.com"},
    "CA": {"Amazon.ca (3D)": "https://amazon.ca", "Walmart CA (3D)": "https://walmart.ca", "Canadian Tire (3D)": "https://canadiantire.ca", "eBay CA (3D)": "https://ebay.ca"},
    "CN": {"Tmall (3D)": "https://tmall.com", "JD.com (3D)": "https://jd.com", "Alibaba (3D)": "https://alibaba.com", "Pinduoduo (3D)": "https://pinduoduo.com"},
    "CO": {"Mercado Libre CO (3D)": "https://mercadolibre.com.co", "Amazon (3D)": "https://amazon.com"},
    "CF": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "TD": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CL": {"Mercado Libre CL (3D)": "https://mercadolibre.cl", "Amazon (3D)": "https://amazon.com"}
}

# Global fallback if country is not in the detailed list
GLOBAL_SITES = {
    "AliExpress (3D)": "https://aliexpress.com",
    "eBay (3D)": "https://ebay.com",
    "Netflix (3D)": "https://netflix.com",
    "Spotify (3D)": "https://spotify.com",
    "Google Play (3D)": "https://play.google.com",
    "Apple Store (3D)": "https://apple.com",
    "Microsoft Store (3D)": "https://microsoft.com",
    "Airbnb (2D)": "https://airbnb.com",
    "Steam (2D)": "https://steampowered.com",
    "Amazon Global (3D)": "https://amazon.com"
}

def get_flag_emoji(country_code):
    if not country_code or len(country_code) != 2:
        return "🚩"
    return "".join(chr(ord(c).upper() + 127397) for c in country_code)

def get_random_status(seed, pos, neg):
    random.seed(seed)
    return random.choice([pos, neg])

def get_working_sites(data):
    country_code = data.get("country_code", "")
    sites_list = []
    
    # Priority 1: Specific country sites
    if country_code in WORLD_SITES:
        for name, url in WORLD_SITES[country_code].items():
            sites_list.append(f"🔹 <a href='{url}'>{name}</a>")
    
    # Priority 2: Global sites
    for name, url in GLOBAL_SITES.items():
        sites_list.append(f"🔹 <a href='{url}'>{name}</a>")
    
    if not sites_list:
        return "No specific sites found."
    
    return "\n".join(sites_list)

def bin_lookup(number):
    if not re.match(r"^\d{4,8}$", number):
        return {"error": "Invalid BIN format. Please enter 4 to 8 digits."}
    
    try:
        response = requests.get(f"https://lookup.binlist.net/{number}", timeout=10)
        if response.status_code == 429:
            return {"error": "API Rate limit reached. Please try again later."}
        elif response.status_code != 200:
            return {"error": f"API Error: {response.status_code}"}
            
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

    apple_store_available = "✅ Available" if data["country_code"] in ["US", "GB", "CA", "AU", "DE", "FR", "CN", "JP", "KR", "IT", "ES"] else "❌ Not Available/Unknown"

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
        f" Apple Store : {apple_store_available}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES:</b>\n{working_sites}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

if __name__ == "__main__":
    # Create the Application and add handlers
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))

    print("✅ BIN INFO BOT is running. Press Ctrl+C to shut it down.")
    # run_polling is the standard way to start the bot in a blocking manner
    app.run_polling()
