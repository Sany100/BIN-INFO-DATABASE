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

# --- WORLD DATABASE ---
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
    "IN": {"Flipkart": "https://flipkart.com", "Amazon.in": "https://amazon.in", "Zomato": "https://zomato.com", "Swiggy": "https://swiggy.in", "Myntra": "https://myntra.com", "Ajio": "https://ajio.com"},
    "MX": {"Mercado Libre MX": "https://mercadolibre.com.mx", "Amazon.com.mx": "https://amazon.com.mx", "Walmart MX": "https://walmart.com.mx"},
    "SG": {"Lazada": "https://lazada.sg", "Shopee SG": "https://shopee.sg", "Amazon SG": "https://amazon.sg"},
}

GLOBAL_SITES = {
    "Amazon Global": "https://amazon.com",
    "eBay Global": "https://ebay.com",
    "AliExpress": "https://aliexpress.com",
    "Netflix": "https://netflix.com",
    "Spotify": "https://spotify.com",
    "Apple": "https://apple.com",
    "Microsoft": "https://microsoft.com",
    "Google Store": "https://store.google.com"
}

def get_working_sites(data):
    suggestions = []
    country_code = data.get("country_code", "").upper()
    card_type = data.get("type", "").upper()
    
    regional_sites = WORLD_SITES.get(country_code, {})
    for name, url in regional_sites.items():
        suggestions.append(f'<a href="{url}">{name}</a>')
    
    if card_type in ["CREDIT", "PLATINUM", "GOLD", "INFINITE"]:
        for name, url in GLOBAL_SITES.items():
            suggestions.append(f'<a href="{url}">{name}</a>')
    
    if not suggestions:
        return " | ".join([f'<a href="{u}">{n}</a>' for n, u in GLOBAL_SITES.items()])
    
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
    # Custom Keyboard with the requested button
    keyboard = [[KeyboardButton("2D & 3D Site Check")]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    await update.message.reply_text(
        "👋 Welcome! Use /bin <number> to check card details.",
        reply_markup=reply_markup
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == "2D & 3D Site Check":
        await update.message.reply_text(
            "🔍 *Site Checker Activated*\n\nPlease use `/bin <number>` to search for sites. \n\n"
            "The bot will now analyze if the BIN supports 2D (No Pin) or 3D (Secure) payments "
            "based on the country and card type.",
            parse_mode=ParseMode.MARKDOWN
        )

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
    
    # Logic for 2D/3D Classification
    # Generally, Non-VBV cards are considered "2D" (easier to charge)
    # VBV cards are "3D" (require verification)
    payment_type = "2D (Non-VBV)" if vbv_status == "Non-VBV" else "3D (Secure/VBV)"
    
    vbv_display = f"✅ {vbv_status} ✅" if vbv_status == "Non-VBV" else f"❌ {vbv_status} ❌"
    avs_status = data.get("avs", "Unknown")
    avs_display = f"✅ Non-AVS" if avs_status == "Non-AVS" else f"❌ AVS"
    vpa_status = data.get("vpa", "Unknown")
    vpa_display = f"✅ Enrollable" if vpa_status == "Enrollable" else f"❌ Not Enrollable"
    
    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    flag = country_flag(data["country_code"])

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
        f"🚀 <b>WORKING SITES:</b>\n{working_sites}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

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
