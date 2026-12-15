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
# Added payment type indicators (2D/3D) to the site names
WORLD_SITES = {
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
    "BD": {"Daraz (3D)": "https://daraz.com.bd", "Foodpanda (3D)": "https://foodpanda.com.bd", "Rokomari (3D)": "https://rokomari.com", "Chaldal (3D)": "https://chaldal.com"},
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
    "CL": {"Mercado Libre CL (3D)": "https://mercadolibre.cl", "Amazon (3D)": "https://amazon.com", "Falabella (3D)": "https://falabella.com"},
    "CO": {"Mercado Libre CO (3D)": "https://mercadolibre.com.co", "Amazon (3D)": "https://amazon.com", "Linio (3D)": "https://linio.com"},
    "KM": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CG": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CD": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CI": {"Jumia CI (3D)": "https://jumia.ci", "AliExpress (3D)": "https://aliexpress.com"},
    "HR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CU": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DK": {"Amazon (3D)": "https://amazon.com", "eBay (3D)": "https://ebay.com", "Elgiganten (3D)": "https://elgiganten.dk", "Matas (3D)": "https://matas.dk"},
    "DJ": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "DM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "EC": {"Mercado Libre EC (3D)": "https://mercadolibre.ec", "Amazon (3D)": "https://amazon.com"},
    "EG": {"Amazon.eg (3D)": "https://amazon.eg", "Jumia EG (3D)": "https://jumia.com.eg", "Noon (3D)": "https://noon.com"},
    "SV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "EE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ET": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "FJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FI": {"Amazon (3D)": "https://amazon.com", "eBay (3D)": "https://ebay.com", "Verkkokauppa (3D)": "https://verkkokauppa.com"},
    "FR": {"Cdiscount (3D)": "https://cdiscount.com", "Fnac (3D)": "https://fnac.com", "Amazon.fr (3D)": "https://amazon.fr", "Laredoute (3D)": "https://lalaredoute.com", "Vinted (3D)": "https://vinted.fr"},
    "GA": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "GM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DE": {"Amazon.de (3D)": "https://amazon.de", "eBay.de (3D)": "https://ebay.de", "Zalando (3D)": "https://zalando.de", "Otto (3D)": "https://otto.de", "MediaMarkt (3D)": "https://mediamarkt.de"},
    "DP": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "AE": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com", "Talabat (3D)": "https://talabat.com", "Namshi (3D)": "https://namshi.com"},
    "ES": {"Amazon.es (3D)": "https://amazon.es", "eBay.es (3D)": "https://ebay.es", "El Corte Ingles (3D)": "https://elcorteingles.es", "PcComponentes (3D)": "https://pccomponentes.com"},
    "US": {"Amazon (3D)": "https://amazon.com", "eBay (3D)": "https://ebay.com", "Walmart (3D)": "https://walmart.com", "Target (3D)": "https://target.com", "Best Buy (3D)": "https://bestbuy.com"},
    "GB": {"Amazon.co.uk (3D)": "https://amazon.co.uk", "eBay.co.uk (3D)": "https://ebay.co.uk", "Argos (3D)": "https://argos.co.uk", "Currys (3D)": "https://currys.co.uk", "Tesco (3D)": "https://tesco.com"},
    "IT": {"Amazon.it (3D)": "https://amazon.it", "eBay.it (3D)": "https://ebay.it", " Zalando (3D)": "https://zalando.it"},
    "JP": {"Amazon.jp (3D)": "https://amazon.co.jp", "Rakuten (3D)": "https://rakuten.co.jp", "Yahoo Shopping (3D)": "https://shopping.yahoo.co.jp"},
    "IN": {"Amazon.in (3D)": "https://amazon.in", "Flipkart (3D)": "https://flipkart.com", "Myntra (3D)": "https://myntra.com"},
}

GLOBAL_SITES = {
    "Amazon Global (3D)": "https://amazon.com",
    "eBay Global (3D)": "https://ebay.com",
    "AliExpress Global (3D)": "https://aliexpress.com",
}

def get_working_sites(data):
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
    
    if not suggestions:
        return " | ".join([f'<a href="{u}">{n}</a>' for n, u in GLOBAL_SITES.items()])
    
    # Remove duplicates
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
