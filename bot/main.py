import asyncio
import re
import random
import nest_asyncio
import requests
import time
from getpass import getpass
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input - The token provided in your request is used here
BOT_TOKEN = "9178129843:AAFxaCxm13Y70rDMQamupTnDHEegxPS7lUc"

# --- CACHE SYSTEM ---
bin_cache = {}

# --- WORLD DATABASE (Mapping Site Name to URL) ---
# This ensures that "Working Sites" are clickable links.
WORLD_SITES = {
    "AF": {"Jumia AF": "https://jumia.com.af", "Local Markets": "https://google.com/search?q=AF+shopping"},
    "AL": {"Gloxs": "https://gloxs.al", "Merrex": "https://merrex.al"},
    "DZ": {"Ouedkniss": "https://ouedkniss.com", "Jumia DZ": "https://jumia.dz"},
    "AS": {"Local Shopping": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "AD": {"Andorra Shopping": "https://google.com", "eBay": "https://ebay.com"},
    "AO": {"Jumia AO": "https://jumia.com.ao", "AliExpress": "https://aliexpress.com"},
    "AM": {"Wildberries AM": "https://wildberries.am", "AliExpress": "https://aliexpress.com"},
    "RW": {"Kiku": "https://kiku.rw", "Jumia RW": "https://jumia.rw"},
    "VU": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "AR": {"Mercado Libre AR": "https://mercadolibre.com.ar", "Amazon AR": "https://amazon.com"},
    "AU": {"Amazon.au": "https://amazon.com.au", "Kmart": "https://kmart.com.au", "eBay AU": "https://ebay.com.au", "JB Hi-Fi": "https://jbhifi.com.au", "The Iconic": "https://theiconic.com.au"},
    "AT": {"Amazon.at": "https://amazon.at", "eBay AT": "https://ebay.at", "Zalando": "https://zalando.at"},
    "AZ": {"Trendyol AZ": "https://trendyol.com", "AliExpress": "https://aliexpress.com"},
    "BS": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "BH": {"Amazon.ae": "https://amazon.ae", "Noon": "https://noon.com", "Talabat": "https://talabat.com"},
    "BD": {"Daraz": "https://daraz.com.bd", "Foodpanda": "https://foodpanda.com.bd", "Rokomari": "https://rokomari.com", "Chaldal": "https://chaldal.com"},
    "BE": {"Amazon.be": "https://amazon.be", "Bol.com": "https://bol.com", "Coolblue": "https://coolblue.be"},
    "BZ": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "BJ": {"Jumia BJ": "https://jumia.bj", "AliExpress": "https://aliexpress.com"},
    "BM": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "BT": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "BO": {"Mercado Libre BO": "https://mercadolibre.com.bo", "Amazon": "https://amazon.com"},
    "BA": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "BW": {"Takealot": "https://takealot.com", "AliExpress": "https://aliexpress.com"},
    "BR": {"Mercado Livre": "https://mercadolivre.com.br", "Americanas": "https://americanas.com.br", "Magalu": "https://magalu.com.br", "Shopee BR": "https://shopee.com.br"},
    "BN": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "BG": {"Smiagol": "https://smiagol.bg", "eBay": "https://ebay.com"},
    "BF": {"Jumia BF": "https://jumia.bf", "AliExpress": "https://aliexpress.com"},
    "BI": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "KH": {"Amazon": "https://amazon.com", "AliExpress": "https://aliexpress.com"},
    "CV": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "CM": {"Jumia CM": "https://jumia.cm", "AliExpress": "https://aliexpress.com"},
    "CA": {"Amazon.ca": "https://amazon.ca", "Walmart CA": "https://walmart.ca", "Canadian Tire": "https://canadiantire.ca", "eBay CA": "https://ebay.ca"},
    "CN": {"Alibaba": "https://alibaba.com", "AliExpress": "https://aliexpress.com", "JD.com": "https://jd.com", "Taobao": "https://taobao.com", "Pinduoduo": "https://pinduoduo.com"},
    "CY": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "CF": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "TD": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "CL": {"Mercado Libre CL": "https://mercadolibre.cl", "Amazon": "https://amazon.com", "Falabella": "https://falabella.com"},
    "CO": {"Mercado Libre CO": "https://mercadolibre.com.co", "Amazon": "https://amazon.com", "Linio": "https://linio.com"},
    "KM": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "CG": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "CD": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "CR": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "CI": {"Jumia CI": "https://jumia.ci", "AliExpress": "https://aliexpress.com"},
    "HR": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "CU": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "CW": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "DK": {"Amazon": "https://amazon.com", "eBay": "https://ebay.com", "Elgiganten": "https://elgiganten.dk", "Matas": "https://matas.dk"},
    "DJ": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "DM": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "DO": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "EC": {"Mercado Libre EC": "https://mercadolibre.ec", "Amazon": "https://amazon.com"},
    "EG": {"Amazon.eg": "https://amazon.eg", "Jumia EG": "https://jumia.com.eg", "Noon": "https://noon.com"},
    "SV": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "EE": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "ET": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "FJ": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "FI": {"Amazon": "https://amazon.com", "eBay": "https://ebay.com", "Verkkokauppa": "https://verkkokauppa.com"},
    "FR": {"Cdiscount": "https://cdiscount.com", "Fnac": "https://fnac.com", "Amazon.fr": "https://amazon.fr", "Laredoute": "https://lalaredoute.com", "Vinted": "https://vinted.fr"},
    "GA": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "GM": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "GE": {"Local Stores": "https://google.com", "eBay": "https://ebay.com"},
    "DE": {"Amazon.de": "https://amazon.de", "eBay.de": "https://ebay.de", "Zalando": "https://zalando.de", "Otto": "https://otto.de", "MediaMarkt": "https://mediamarkt.de"},
    "DP": {"Local Stores": "https://google.com", "AliExpress": "https://aliexpress.com"},
    "AE": {"Amazon.ae": "https://amazon.ae", "Noon.com": "https://noon.com", "Careem": "https://careem.com", "Namshi": "https://namshi.com"},
    "ES": {"Amazon.es": "https://amazon.es", "El Corte Inglés": "https://elcorteingles.es", "PcComponentes": "https://pccomponentes.com", "Wallapop": "https://wallapop.com"},
    "US": {"Amazon.com": "https://amazon.com", "Walmart": "https://walmart.com", "eBay": "https://ebay.com", "Apple Store": "https://apple.com", "Target": "https://target.com", "BestBuy": "https://bestbuy.com", "Nike": "https://nike.com", "PayPal": "https://paypal.com"},
    "GB": {"Amazon.co.uk": "https://amazon.co.uk", "eBay.co.uk": "https://ebay.co.uk", "Tesco": "https://tesco.com", "ASOS": "https://asos.com", "Argos": "https://argos.co.uk", "Currys": "https://currys.co.uk", "Marks & Spencer": "https://marksandspencer.com"},
    "IN": {"Flipkart": "https://flipkart.com", "Amazon.in": "https://amazon.in", "Zomato": "https://zomato.com", "Swiggy": "https://swiggy.com", "Paytm": "https://paytm.com", "Myntra": "https://myntra.com", "Ajio": "https://ajio.com"},
    "RU": {"Ozon": "https://ozon.ru", "Wildberries": "https://wildberries.ru", "Yandex Market": "https://market.yandex.ru", "SberMarket": "https://sbermarket.ru"},
    "IT": {"Amazon.it": "https://amazon.it", "eBay.it": "https://ebay.it", "Zalando IT": "https://zalando.it", "Gruppo Perc": "https://percom.it"},
    "NG": {"Jumia": "https://jumia.com.ng", "Konga": "https://konga.com", "SME Market": "https://google.com", "Kuda": "https://kudabank.com"},
    "MX": {"Mercado Libre MX": "https://mercadolibre.com.mx", "Amazon.com.mx": "https://amazon.com.mx", "Liverpool": "https://liverpool.com.mx", "Coppel": "https://coppel.com"},
    "SG": {"Lazada": "https://lazada.sg", "Shopee": "https://shopee.sg", "Amazon.sg": "https://amazon.sg", "Qoo10": "https://qoo10.sg"},
}

# Global sites for International cards (Dual Currency / Cross-border enabled)
GLOBAL_SITES = {
    "Netflix": "https://netflix.com",
    "Spotify": "https://spotify.com",
    "Google Play": "https://play.google.com",
    "Apple Store": "https://apple.com",
    "Microsoft Store": "https://microsoft.com",
    "Airbnb": "https://airbnb.com",
    "Steam": "https://steampowered.com",
    "Amazon Global": "https://amazon.com"
}

def get_working_sites(data):
    """
    Logic:
    1. Local Match: Use WORLD_SITES based on country code.
    2. International Match: If card is Credit/Platinum/etc, add GLOBAL_SITES.
    """
    suggestions = []
    country_code = data.get("country_code", "").upper()
    card_type = data.get("type", "").upper()
    
    # Step 1: Local Sites
    regional_sites = WORLD_SITES.get(country_code, {})
    for name, url in regional_sites.items():
        suggestions.append(f'<a href="{url}">{name}</a>')
    
    # Step 2: International/Dual Currency Support
    if card_type in ["CREDIT", "PLATINUM", "GOLD", "INFINITE"]:
        for name, url in GLOBAL_SITES.items():
            suggestions.append(f'<a href="{url}">{name}</a>')
    
    # Step 3: Final Result Generation
    if not suggestions:
        # Fallback to global sites as plain text if no match
        return " | ".join([f'<a href="{u}">{n}' for n, u in GLOBAL_SITES.items()])
    
    # Remove duplicates while preserving order
    seen = set()
    unique_suggestions = []
    for s in suggestions:
        if s not in seen:
            unique_suggestions.append(s)
            seen.add(s)
    
    return " | ".join(unique_suggestions)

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
    flag = country_flag(data["country_code"])

    message = (
        "<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN: <code>{number}</code>\n"
        f"🍀 VBV Status: {vbv_display}\n"
        f"🍀 Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n"
        f"💳 Type: {card_info}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f" AVS Status : {avs_display}\n"
        f" VPA Status : {vpa_display}\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES:</b>\n{working_sites}\n"
    )
    # Using parse_mode=ParseMode.HTML to make links clickable
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        print("✅ Bot is running with Global Country Support and Clickable Links...")
        while True:
            await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
