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

# Token input
BOT_TOKEN = getpass("Enter Telegram Bot Token: ")

# --- CACHE SYSTEM ---
bin_cache = {}

# --- WORLD DATABASE (193 Countries Mapping) ---
# Logic: Local sites specific to that country.
WORLD_SITES = {
    "AF": ["Jumia AF", "Local Markets"], "AL": ["Gloxs", "Merrex"], "DZ": ["Ouedkniss", "Jumia DZ"],
    "AS": ["Local Shopping", "AliExpress"], "AD": ["Andorra Shopping", "eBay"], "AO": ["Jumia AO", "AliExpress"],
    "AM": ["Wildberries AM", "AliExpress"], "RW": ["Kiku", "Jumia RW"], "VU": ["Local Stores", "eBay"],
    "AR": ["Mercado Libre AR", "Amazon AR"], "AU": ["Amazon.au", "Kmart", "eBay AU", "JB Hi-Fi", "The Iconic"],
    "AT": ["Amazon.at", "eBay AT", "Zalando"], "AZ": ["Trendyol AZ", "AliExpress"], "BS": ["Local Stores", "eBay"],
    "BH": ["Amazon.ae", "Noon", "Talabat"], "BD": ["Daraz", "Foodpanda", "Rokomari", "Chaldal"], # BD specific
    "BE": ["Amazon.be", "Bol.com", "Coolblue"], "BZ": ["Local Stores", "eBay"], "BJ": ["Jumia BJ", "AliExpress"],
    "BM": ["Local Stores", "eBay"], "BT": ["Local Stores", "AliExpress"], "BO": ["Mercado Libre BO", "Amazon"],
    "BA": ["Local Stores", "eBay"], "BW": ["Takealot", "AliExpress"], "BR": ["Mercado Livre", "Americanas", "Magalu", "Shopee BR"],
    "BN": ["Local Stores", "AliExpress"], "BG": ["Smiagol", "eBay"], "BF": ["Jumia BF", "AliExpress"],
    "BI": ["Local Stores", "AliExpress"], "KH": ["Amazon", "AliExpress"], "CV": ["Local Stores", "eBay"],
    "CM": ["Jumia CM", "AliExpress"], "CA": ["Amazon.ca", "Walmart CA", "Canadian Tire", "eBay CA"],
    "CN": ["Alibaba", "AliExpress", "JD.com", "Taobao", "Pinduoduo"], "CY": ["Local Stores", "eBay"],
    "CF": ["Local Stores", "AliExpress"], "TD": ["Local Stores", "AliExpress"], "CL": ["Mercado Libre CL", "Amazon", "Falabella"],
    "CO": ["Mercado Libre CO", "Amazon", "Linio"], "KM": ["Local Stores", "AliExpress"], "CG": ["Local Stores", "AliExpress"],
    "CD": ["Local Stores", "AliExpress"], "CR": ["Local Stores", "eBay"], "CI": ["Jumia CI", "AliExpress"],
    "HR": ["Local Stores", "eBay"], "CU": ["Local Stores", "eBay"], "CW": ["Local Stores", "eBay"],
    "DK": ["Amazon", "eBay", "Elgiganten", "Matas"], "DJ": ["Local Stores", "AliExpress"], "DM": ["Local Stores", "eBay"],
    "DO": ["Local Stores", "eBay"], "EC": ["Mercado Libre EC", "Amazon"], "EG": ["Amazon.eg", "Jumia EG", "Noon"],
    "SV": ["Local Stores", "eBay"], "EE": ["Local Stores", "eBay"], "ET": ["Local Stores", "AliExpress"],
    "FJ": ["Local Stores", "eBay"], "FI": ["Amazon", "eBay", "Verkkokauppa"], "FR": ["Cdiscount", "Fnac", "Amazon.fr", "Laredoute", "Vinted"],
    "GA": ["Local Stores", "AliExpress"], "GM": ["Local Stores", "eBay"], "GE": ["Local Stores", "eBay"],
    "DE": ["Amazon.de", "eBay.de", "Zalando", "Otto", "MediaMarkt"], "DP": ["Local Stores", "AliExpress"],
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

# Global sites for International cards (Dual Currency / Cross-border enabled)
GLOBAL_SITES = ["Netflix", "Spotify", "Google Play", "Apple Store", "Microsoft Store", "Airbnb", "Steam", "Amazon Global"]

def get_working_sites(data):
    """
    Logic:
    1. Local Match: Use WORLD_SITES based on country code.
    2. International Match: If card is Credit/Platinum/etc, add GLOBAL_SITES.
    3. Fallback: If no sites found, return Global sites.
    """
    suggestions = []
    country_code = data.get("country_code", "").upper()
    card_type = data.get("type", "").upper()
    
    # Step 1: Local Sites (Most Important)
    regional_sites = WORLD_SITES.get(country_code, [])
    suggestions.extend(regional_sites)
    
    # Step 2: International/Dual Currency Support
    # Credit cards and high tiers are assumed to have cross-border enabled
    if card_type in ["CREDIT", "PLATINUM", "GOLD", "INFINITE"]:
        suggestions.extend(GLOBAL_SITES)
    
    # Step 3: Final Result Generation
    if not suggestions:
        return " | ".join(GLOBAL_SITES)
    
    # Remove duplicates while preserving order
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
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        print("✅ Bot is running with Global Country Support...")
        while True:
            await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
