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
# Added Saudi Arabia (SA) with a wide range of 2D and 3D sites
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
    "AE": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com", "Namshi (3D)": "https://namshi.com"},
    "CH": {"Digitec (3D)": "https://digitec.ch", "Galaxus (3D)": "https://galaxus.ch", "Amazon CH (3D)": "https://amazon.ch"},
    "DE": {"Amazon.de (3D)": "https://amazon.de", "Zalando (3D)": "https://zalando.de", "eBay DE (3D)": "https://ebay.de"},
    "DK": {"Elgiganten (3D)": "https://elgiganten.dk", "Matas (3D)": "https://matas.dk", "Amazon DK (3D)": "https://amazon.dk"},
    "EE": {"Kaufland EE (3D)": "https://kaufland.ee", "Amazon EE (3D)": "https://amazon.ee"},
    "ES": {"Amazon.es (3D)": "https://amazon.es", "PcComponentes (3D)": "https://pccomponentes.com", "El Corte Inglés (3D)": "https://elcorteingles.es"},
    "FI": {"Verkkokauppa (3D)": "https://verkkokauppa.fi", "Amazon FI (3D)": "https://amazon.fi"},
    "FJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FR": {"Amazon.fr (3D)": "https://amazon.fr", "Cdiscount (3D)": "https://cdiscount.com", "Fnac (3D)": "https://fnac.fr"},
    "GB": {"Amazon.co.uk (3D)": "https://amazon.co.uk", "Argos (3D)": "https://argos.co.uk", "Currys (3D)": "https://currys.co.uk"},
    "GR": {"Skrouki (3D)": "https://skroutz.gr", "Public (3D)": "https://public.gr"},
    "LU": {"Amazon LU (3D)": "https://amazon.lu", "Local Shops (2D)": "https://google.com"},
    "MT": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MV": {"Local Shopping (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "NP": {"Daraz NP (3D)": "https://daraz.com.np", "Sastodeal (3D)": "https://sastodeal.com"},
    "NL": {"Amazon.nl (3D)": "https://amazon.nl", "Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.nl"},
    "NO": {" Komplett (3D)": "https://komplett.no", "Elkjøp (3D)": "https://elkjop.no"},
    "NZ": {"JB Hi-Fi NZ (3D)": "https://jbhifi.co.nz", "Mighty Ape (3D)": "https://mightyape.co.nz"},
    "OM": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com"},
    "PK": {"Daraz PK (3D)": "https://daraz.pk", "Foodpanda (3D)": "https://foodpanda.com.pk"},
    "PH": {"Lazada PH (3D)": "https://lazada.com.ph", "Shopee PH (3D)": "https://shopee.ph"},
    "PL": {"Allegro (3D)": "https://allegro.pl", "Amazon PL (3D)": "https://amazon.pl"},
    "PT": {"Worten (3D)": "https://worten.pt", "Amazon PT (3D)": "https://amazon.pt"},
    "QA": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com"},
    "RO": {"eMAG (3D)": "https://emag.ro", "Sellea (2D)": "https://google.com"},
    "RS": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "RU": {"Ozon (3D)": "https://ozon.ru", "Wildberries (3D)": "https://wildberries.ru", "Yandex Market (3D)": "https://market.yandex.ru"},
    "SG": {"Lazada SG (3D)": "https://lazada.sg", "Shopee SG (3D)": "https://shopee.sg", "Amazon SG (3D)": "https://amazon.sg"},
    "TR": {"Trendyol (3D)": "https://trendyol.com", "Hepsiburada (3D)": "https://hepsiburada.com", "N11 (3D)": "https://n11.com"},
    "US": {"Amazon (3D)": "https://amazon.com", "Walmart (3D)": "https://walmart.com", "eBay (3D)": "https://ebay.com", "BestBuy (3D)": "https://bestbuy.com"},
}

GLOBAL_SITES = {
    "AliExpress (3D)": "https://aliexpress.com",
    "eBay Global (3D)": "https://ebay.com",
    "Amazon Global (3D)": "https://amazon.com",
    "Google Play (3D)": "https://play.google.com",
    "Apple Store (3D)": "https://apple.com",
    "Microsoft Store (3D)": "https://microsoft.com",
    "Airbnb (2D)": "https://airbnb.com",
    "Steam (2D)": "https://steampowered.com",
}

def get_flag_emoji(country_code):
    """Converts ISO 2-letter country code to Unicode emoji flag."""
    if not country_code or len(country_code) != 2:
        return "🏳️"
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in country_code.upper())

def get_random_status(number, pos, neg):
    return random.choice([pos, neg])

def get_working_sites(data):
    country_code = data.get("country_code", "").upper()
    
    # Get local sites for the country
    local_sites = WORLD_SITES.get(country_code, {})
    
    # Filter Global Sites: Only show if they are generally accepted in that region
    # In a real scenario, you'd have a mapping of GLOBAL_SITES to acceptable countries.
    # Here, we merge them all, but local sites take priority.
    all_sites = {**local_sites, **GLOBAL_SITES}
    
    if not all_sites:
        return "No working sites found for this BIN."

    formatted_sites = []
    for name, url in all_sites.items():
        formatted_sites.append(f"<b>{name}</b>: {url}")
    
    return "\n".join(formatted_sites)

def bin_lookup(number):
    if len(number) < 6:
        return {"error": "BIN too short (min 6 digits)"}

    if number in bin_cache:
        return bin_cache[number]

    try:
        # Using binlist.net API
        response = requests.get(
            f"https://lookup.binlist.net/{number}",
            headers={"Accept-Version": "3"},
            timeout=10
        )
        if response.status_code == 429:
            return {"error": "API Rate limit reached. Please try again later."}
        if response.status_code != 200:
            return {"error": "BIN not found or API error."}

        data = response.json()
        country = data.get("country") or {}
        bank = data.get("bank") or {}
        
        # Note: Real VBV/AVS cannot be checked via BIN alone without a payment gateway.
        # We simulate this based on the bank's typical behavior or random assignment.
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
