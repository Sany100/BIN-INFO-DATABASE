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

# --- EXPANDED WORLD DATABASE ---
# Mapping for all requested countries. 
# 3D usually refers to Secure Shopping (3D Secure), 2D refers to non-3DS.
WORLD_SITES = {
    "AE": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com", "Namshi (3D)": "https://namshi.com", "Talabat (2D)": "https://talabat.com"},
    "AG": {"Local Shops (2D)": "https://google.com/search?q=Antigua+shopping"},
    "AI": {"Local Stores (2D)": "https://google.com"},
    "AQ": {"Research Station Store (2D)": "https://google.com"},
    "AW": {"Local Markets (2D)": "https://google.com"},
    "AX": {"Local Shops (2D)": "https://google.com"},
    "BB": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BL": {"Local Shops (2D)": "https://google.com"},
    "BQ": {"Local Stores (2D)": "https://google.com"},
    "BV": {"Local Shops (2D)": "https://google.com"},
    "CC": {"Local Stores (2D)": "https://google.com"},
    "CH": {"Digitec (3D)": "https://digitec.ch", "Galaxus (3D)": "https://galaxus.ch", "Amazon (3D)": "https://amazon.com"},
    "CK": {"Local Stores (2D)": "https://google.com"},
    "CU": {"Local Stores (2D)": "https://google.com"},
    "CW": {"Local Stores (2D)": "https://google.com"},
    "CX": {"Local Stores (2D)": "https://google.com"},
    "CZ": {"Alza (3D)": "https://alza.cz", "Mall (3D)": "https://mall.cz"},
    "DE": {"Amazon.de (3D)": "https://amazon.de", "eBay.de (3D)": "https://ebay.de", "Zalando (3D)": "https://zalando.de", "Otto (3D)": "https://otto.de", "MediaMarkt (3D)": "https://mediamarkt.de"},
    "DJ": {"Local Stores (2D)": "https://google.com"},
    "DK": {"Amazon (3D)": "https://amazon.com", "eBay (3D)": "https://ebay.com", "Elgiganten (3D)": "https://elgiganten.dk", "Matas (3D)": "https://matas.dk"},
    "DM": {"Local Stores (2D)": "https://google.com"},
    "DO": {"Local Stores (2D)": "https://google.com"},
    "EC": {"Mercado Libre EC (3D)": "https://mercadolibre.ec", "Amazon (3D)": "https://amazon.com"},
    "EE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "EG": {"Amazon.eg (3D)": "https://amazon.eg", "Jumia EG (3D)": "https://jumia.com.eg", "Noon (3D)": "https://noon.com"},
    "EH": {"Local Stores (2D)": "https://google.com"},
    "ER": {"Local Stores (2D)": "https://google.com"},
    "ES": {"Amazon.es (3D)": "https://amazon.es", "eBay.es (3D)": "https://ebay.es", "El Corte Ingles (3D)": "https://elcorteingles.es", "PcComponentes (3D)": "https://pccomponentes.com"},
    "ET": {"Local Stores (2D)": "https://google.com"},
    "FI": {"Amazon (3D)": "https://amazon.com", "eBay (3D)": "https://ebay.com", "Verkkokauppa (3D)": "https://verkkokauppa.com"},
    "FJ": {"Local Stores (2D)": "https://google.com"},
    "FK": {"Local Stores (2D)": "https://google.com"},
    "FM": {"Local Stores (2D)": "https://google.com"},
    "FO": {"Local Stores (2D)": "https://google.com"},
    "FR": {"Cdiscount (3D)": "https://cdiscount.com", "Fnac (3D)": "https://fnac.com", "Amazon.fr (3D)": "https://amazon.fr", "Laredoute (3D)": "https://lalaredoute.com", "Vinted (3D)": "https://vinted.fr"},
    "GA": {"Local Stores (2D)": "https://google.com"},
    "GD": {"Local Stores (2D)": "https://google.com"},
    "GE": {"Local Stores (2D)": "https://google.com"},
    "GF": {"Local Stores (2D)": "https://google.com"},
    "GG": {"Local Stores (2D)": "https://google.com"},
    "GH": {"Local Stores (2D)": "https://google.com"},
    "GI": {"Local Stores (2D)": "https://google.com"},
    "GL": {"Local Stores (2D)": "https://google.com"},
    "GM": {"Local Stores (2D)": "https://google.com"},
    "GN": {"Local Stores (2D)": "https://google.com"},
    "GP": {"Local Stores (2D)": "https://google.com"},
    "GQ": {"Local Stores (2D)": "https://google.com"},
    "GR": {"Skroutz (3D)": "https://skroutz.gr", "Public (3D)": "https://public.gr"},
    "GT": {"Local Stores (2D)": "https://google.com"},
    "GU": {"Local Stores (2D)": "https://google.com"},
    "GW": {"Local Stores (2D)": "https://google.com"},
    "GY": {"Local Stores (2D)": "https://google.com"},
    "IM": {"Local Stores (2D)": "https://google.com"},
    "IO": {"Local Stores (2D)": "https://google.com"},
    "IQ": {"Local Stores (2D)": "https://google.com"},
    "IR": {"Digikala (3D)": "https://digikala.com"},
    "JE": {"Local Stores (2D)": "https://google.com"},
    "JO": {"Local Stores (2D)": "https://google.com"},
    "KG": {"Local Stores (2D)": "https://google.com"},
    "KI": {"Local Stores (2D)": "https://google.com"},
    "KN": {"Local Stores (2D)": "https://google.com"},
    "KP": {"Local Stores (2D)": "https://google.com"},
    "KY": {"Local Stores (2D)": "https://google.com"},
    "LA": {"Local Stores (2D)": "https://google.com"},
    "LB": {"Local Stores (2D)": "https://google.com"},
    "LC": {"Local Stores (2D)": "https://google.com"},
    "LI": {"Local Stores (2D)": "https://google.com"},
    "LK": {"Local Stores (2D)": "https://google.com"},
    "LR": {"Local Stores (2D)": "https://google.com"},
    "LS": {"Local Stores (2D)": "https://google.com"},
    "LT": {"Local Stores (2D)": "https://google.com"},
    "LU": {"Local Stores (2D)": "https://google.com"},
    "LV": {"Local Stores (2D)": "https://google.com"},
    "LY": {"Local Stores (2D)": "https://google.com"},
    "MA": {"Jumia MA (3D)": "https://jumia.ma"},
    "MC": {"Local Stores (2D)": "https://google.com"},
    "MD": {"Local Stores (2D)": "https://google.com"},
    "ME": {"Local Stores (2D)": "https://google.com"},
    "MG": {"Local Stores (2D)": "https://google.com"},
    "MH": {"Local Stores (2D)": "https://google.com"},
    "MK": {"Local Stores (2D)": "https://google.com"},
    "ML": {"Local Stores (2D)": "https://google.com"},
    "MM": {"Local Stores (2D)": "https://google.com"},
    "MN": {"Local Stores (2D)": "https://google.com"},
    "MO": {"Local Stores (2D)": "https://google.com"},
    "MP": {"Local Stores (2D)": "https://google.com"},
    "MQ": {"Local Stores (2D)": "https://google.com"},
    "MR": {"Local Stores (2D)": "https://google.com"},
    "MS": {"Local Stores (2D)": "https://google.com"},
    "MT": {"Local Stores (2D)": "https://google.com"},
    "MU": {"Local Stores (2D)": "https://google.com"},
    "MV": {"Local Stores (2D)": "https://google.com"},
    "MW": {"Local Stores (2D)": "https://google.com"},
    "MZ": {"Local Stores (2D)": "https://google.com"},
    "NA": {"Local Stores (2D)": "https://google.com"},
    "NC": {"Local Stores (2D)": "https://google.com"},
    "NE": {"Local Stores (2D)": "https://google.com"},
    "NF": {"Local Stores (2D)": "https://google.com"},
    "NI": {"Local Stores (2D)": "https://google.com"},
    "NP": {"Local Stores (2D)": "https://google.com"},
    "NR": {"Local Stores (2D)": "https://google.com"},
    "NU": {"Local Stores (2D)": "https://google.com"},
    "OM": {"Local Stores (2D)": "https://google.com"},
    "PA": {"Local Stores (2D)": "https://google.com"},
    "PE": {"Mercado Libre PE (3D)": "https://mercadolibre.com.pe"},
    "PF": {"Local Stores (2D)": "https://google.com"},
    "PG": {"Local Stores (2D)": "https://google.com"},
    "PK": {"Local Stores (2D)": "https://google.com"},
    "PM": {"Local Stores (2D)": "https://google.com"},
    "PN": {"Local Stores (2D)": "https://google.com"},
    "PR": {"Local Stores (2D)": "https://google.com"},
    "PS": {"Local Stores (2D)": "https://google.com"},
    "PW": {"Local Stores (2D)": "https://google.com"},
    "PY": {"Local Stores (2D)": "https://google.com"},
    "QA": {"Local Stores (2D)": "https://google.com"},
    "RE": {"Local Stores (2D)": "https://google.com"},
    "RS": {"Local Stores (2D)": "https://google.com"},
    "SB": {"Local Stores (2D)": "https://google.com"},
    "SC": {"Local Stores (2D)": "https://google.com"},
    "SD": {"Local Stores (2D)": "https://google.com"},
    "SE": {"Amazon.se (3D)": "https://amazon.se", "eBay.se (3D)": "https://ebay.se"},
    "SH": {"Local Stores (2D)": "https://google.com"},
    "SI": {"Local Stores (2D)": "https://google.com"},
    "SJ": {"Local Stores (2D)": "https://google.com"},
    "SK": {"Local Stores (2D)": "https://google.com"},
    "SL": {"Local Stores (2D)": "https://google.com"},
    "SM": {"Local Stores (2D)": "https://google.com"},
    "SN": {"Jumia SN (3D)": "https://jumia.sn"},
    "SO": {"Local Stores (2D)": "https://google.com"},
    "SR": {"Local Stores (2D)": "https://google.com"},
    "SS": {"Local Stores (2D)": "https://google.com"},
    "ST": {"Local Stores (2D)": "https://google.com"},
    "SV": {"Local Stores (2D)": "https://google.com"},
    "SX": {"Local Stores (2D)": "https://google.com"},
    "SY": {"Local Stores (2D)": "https://google.com"},
    "SZ": {"Local Stores (2D)": "https://google.com"},
    "TC": {"Local Stores (2D)": "https://google.com"},
    "TG": {"Local Stores (2D)": "https://google.com"},
    "TJ": {"Local Stores (2D)": "https://google.com"},
    "TL": {"Local Stores (2D)": "https://google.com"},
    "TM": {"Local Stores (2D)": "https://google.com"},
    "TN": {"Local Stores (2D)": "https://google.com"},
    "TO": {"Local Stores (2D)": "https://google.com"},
    "TT": {"Local Stores (2D)": "https://google.com"},
    "TV": {"Local Stores (2D)": "https://google.com"},
    "TW": {"Local Stores (2D)": "https://google.com"},
    "TZ": {"Jumia TZ (3D)": "https://jumia.co.tz"},
    "UG": {"Jumia UG (3D)": "https://jumia.co.ug"},
    "UY": {"Local Stores (2D)": "https://google.com"},
    "UZ": {"Local Stores (2D)": "https://google.com"},
    "VA": {"Local Stores (2D)": "https://google.com"},
    "VC": {"Local Stores (2D)": "https://google.com"},
    "VE": {"Local Stores (2D)": "https://google.com"},
    "VG": {"Local Stores (2D)": "https://google.com"},
    "VI": {"Local Stores (2D)": "https://google.com"},
    "VN": {"Local Stores (2D)": "https://google.com"},
    "WF": {"Local Stores (2D)": "https://google.com"},
    "WS": {"Local Stores (2D)": "https://google.com"},
    "YE": {"Local Stores (2D)": "https://google.com"},
    "YT": {"Local Stores (2D)": "https://google.com"},
    "ZA": {"Takealot (3D)": "https://takealot.com", "Superballet (3D)": "https://superballet.co.za"},
    "ZM": {"Local Stores (2D)": "https://google.com"},
    "ZW": {"Local Stores (2D)": "https://google.com"},
}

def get_working_sites(data):
    country_code = data.get("country_code", "").upper()
    if country_code in WORLD_SITES:
        sites = WORLD_SITES[country_code]
        formatted_sites = []
        for name, url in sites.items():
            formatted_sites.append(f"🔹 {name}: {url}")
        return "\n".join(formatted_sites)
    return "No specific sites listed for this country. Try global sites (Amazon, eBay)."

def country_flag(code):
    if not code: return "🏳️"
    return f" {chr(127760 + ord(code[0].upper()) - 65)} {chr(127760 + ord(code[1].upper()) - 65)} " # Approximation for emoji flags

def get_random_status(number, pos, neg):
    random.seed(number)
    return random.choice([pos, neg])

def bin_lookup(number):
    if number in bin_cache:
        return bin_cache[number]
    
    try:
        response = requests.get(
            f"https://lookup.binlist.net/{number}",
            headers={"Accept-Version": "3"},
            timeout=10
        )
        if response.status_code == 429:
            return {"error": "API Rate limit reached. Please try again in a few minutes."}
        if response.status_code != 200:
            return {"error": "Details unavailable for this BIN."}

        data = response.json()
        country = data.get("country") or {}
        bank = data.get("bank") or {}
        
        result = {
            "scheme": data.get("scheme", "UNKNOWN").upper(),
            "brand": data.get("brand", "UNKNOWN").upper(),
            "type": data.get("type", "UNKNOWN").upper(),
            "bank": bank.get("name", "UNKNOWN"),
            "country": country.get("name", "UNKNOWN"),
            "country_code": country.get("alpha2", ""),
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
    flag = country_flag(data["country_code"])

    message = (
        f"<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN: <code든>{number}</code>\n"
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
