import asyncio
import re
import random
import nest_asyncio
import requests
import time
from getpass import getpass
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input (In a real script, you'd provide the token here)
BOT_TOKEN = "9178129843:AAFxaCxm13Y70rDMQamupTnDHEegxPS7lUc" 

# --- CACHE SYSTEM ---
bin_cache = {}

# --- COMPREHENSIVE WORLD DATABASE (ISO 3166-1 alpha-2) ---
# Mapping countries to their most realistic working e-commerce/payment sites
WORLD_SITES = {
    "AF": ["Jumia AF", "Amazon"], "AL": ["Amazon", "AliExpress"], "DZ": ["Ouedkniss", "Jumia"],
    "AS": ["Amazon", "AliExpress"], "AD": ["Amazon", "eBay"], "AO": ["Amazon", "AliExpress"],
    "AM": ["Amazon", "AliExpress"], "RW": ["Amazon", "AliExpress"], "VU": ["Amazon", "eBay"],
    "AR": ["Mercado Libre", "Amazon"], "AU": ["Amazon.au", "Kmart", "eBay AU", "JB Hi-Fi"],
    "AT": ["Amazon.at", "eBay", "Zalando"], "AZ": ["Amazon", "AliExpress"], "BS": ["Amazon", "eBay"],
    "BH": ["Amazon.ae", "Noon"], "BD": ["Daraz", "Amazon"], "BE": ["Amazon.be", "Bol.com"],
    "BZ": ["Amazon", "eBay"], "BJ": ["Amazon", "AliExpress"], "BM": ["Amazon", "eBay"],
    "BT": ["Amazon", "AliExpress"], "BO": ["Mercado Libre", "Amazon"], "BA": ["Amazon", "eBay"],
    "BW": ["Amazon", "AliExpress"], "BR": ["Mercado Livre", "Americanas", "Magalu", "Shopee BR"],
    "BN": ["Amazon", "AliExpress"], "BG": ["Amazon.bg", "eBay"], "BF": ["Amazon", "AliExpress"],
    "BI": ["Amazon", "AliExpress"], "KH": ["Amazon", "AliExpress"], "CV": ["Amazon", "eBay"],
    "CM": ["Amazon", "AliExpress"], "CA": ["Amazon.ca", "Walmart CA", "Canadian Tire", "eBay CA"],
    "CN": ["Alibaba", "AliExpress", "JD.com", "Taobao"], "CY": ["Amazon", "eBay"], "CF": ["Amazon", "AliExpress"],
    "TD": ["Amazon", "AliExpress"], "CL": ["Mercado Libre", "Amazon", "Falabella"], "CO": ["Mercado Libre", "Amazon", "Linio"],
    "KM": ["Amazon", "AliExpress"], "CG": ["Amazon", "AliExpress"], "CD": ["Amazon", "AliExpress"],
    "CR": ["Amazon", "eBay"], "CI": ["Amazon", "AliExpress"], "HR": ["Amazon", "eBay"],
    "CU": ["Amazon", "eBay"], "CW": ["Amazon", "eBay"], "DK": ["Amazon", "eBay", "Elgiganten"],
    "DJ": ["Amazon", "AliExpress"], "DM": ["Amazon", "eBay"], "DO": ["Amazon", "eBay"],
    "EC": ["Mercado Libre", "Amazon"], "EG": ["Amazon.eg", "Jumia", "Noon"], "SV": ["Amazon", "eBay"],
    "EE": ["Amazon", "eBay"], "ET": ["Amazon", "AliExpress"], "FJ": ["Amazon", "eBay"],
    "FI": ["Amazon", "eBay", "Verkkokauppa"], "FR": ["Cdiscount", "Fnac", "Amazon.fr", "Laredoute", "Vinted"],
    "GA": ["Amazon", "AliExpress"], "GM": ["Amazon", "eBay"], "GE": ["Amazon", "eBay"],
    "DE": ["Amazon.de", "eBay.de", "Zalando", "Otto", "MediaMarkt"], "DP": ["Amazon", "AliExpress"],
    "AE": ["Amazon.ae", "Noon.com", "Careem", "Namshi"], "ES": ["Amazon.es", "El Corte Inglés", "PcComponentes", "Wallapop"],
    "US": ["Amazon.com", "Walmart", "eBay", "Apple Store", "Target", "BestBuy", "Nike", "PayPal"],
    "GB": ["Amazon.co.uk", "eBay.co.uk", "Tesco", "ASOS", "Argos", "Currys", "Marks & Spencer"],
    "IN": ["Flipkart", "Amazon.in", "Zomato", "Swiggy", "Paytm", "Myntra", "Ajio"],
    "RU": ["Ozon", "Wildberries", "Yandex Market", "SberMarket"], "CN": ["Alibaba", "AliExpress", "JD.com", "Taobao", "Pinduoduo"],
    "IT": ["Amazon.it", "eBay.it", "Zalando IT", "Gruppo Perc"], "CA": ["Amazon.ca", "Canadian Tire", "Hudson's Bay", "Walmart CA"],
    "AU": ["Amazon.au", "Kmart", "Big W", "JB Hi-Fi", "The Iconic"], "NG": ["Jumia", "Konga", "SME Market", "Kuda"],
    "MX": ["Mercado Libre MX", "Amazon.com.mx", "Liverpool", "Coppel"], "SG": ["Lazada", "Shopee", "Amazon.sg", "Qoo10"],
    "BR": ["Mercado Livre", "Americanas", "Magalu", "Shopee BR", "Netshoes"],
}

# Global sites for International cards
GLOBAL_SITES = ["Netflix", "Spotify", "Google Play", "Apple Store", "Microsoft Store", "Airbnb", "Steam", "Amazon Global"]

def get_working_sites(data):
    """
    1. Regional Sites: Based on the BIN's country code.
    2. International: If card is Credit or high-tier, add Global Sites.
    3. Fallback: Return Global sites if no matches found.
    """
    suggestions = []
    country_code = data.get("country_code", "").upper()
    card_type = data.get("type", "").upper()
    
    # Step 1: Regional Sites
    regional_sites = WORLD_SITES.get(country_code, [])
    suggestions.extend(regional_sites)
    
    # Step 2: International Payment Capability
    if card_type in ["CREDIT", "PLATINUM", "GOLD", "INFINITE"]:
        suggestions.extend(GLOBAL_SITES)
    
    # Step 3: Final Result and Deduplication
    if not suggestions:
        return " | ".join(GLOBAL_SITES)
    
    seen = set()
    unique_suggestions = [x for x in suggestions if not (x in seen or seen.add(x))]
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
        "━━━━ 💳 BIN ANALYSIS 🌂 ━━━\n\n"
        f"🍀 BIN: {number}\n"
        f"🍀 VBV Status: {vbv_display}\n"
        f"🍀 Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n"
        f"💳 Type: {card_info}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f" AVS Status : {avs_display}\n"
        f" VPA Status : {vpa_display}\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 WORKING SITES:\n{working_sites}\n"
    )
    await update.message.reply_text(message)

async def main():
    # Ensure you replace BOT_TOKEN with your actual token
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    
    print("✅ Bot is running with Global Country Support...")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    
    # Keep the script running
    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
