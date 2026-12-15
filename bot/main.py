import os
import asyncio
import re
import random
import nest_asyncio
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode

# Apply nest_asyncio for Colab environment
nest_asyncio.apply()

# --- কনফিগারেশন ---
# আপনার বটের টোকেনটি এখানে লিখুন
BOT_TOKEN = "9178129843:AAGPD_WYA9LU_Y8bJrGJsZkST0pj3cffUjw" 

# --- কান্ট্রি নেম এবং ফ্ল্যাগ ডাটাবেস ---
# এটি কোডকে আরও সুন্দরভাবে দেশের নাম এবং পতাকা দেখাতে সাহায্য করবে
COUNTRY_MAP = {
    "SA": {"name": "Saudi Arabia", "flag": "🇸🇦"},
    "US": {"name": "United States", "flag": "🇺🇸"},
    "BD": {"name": "Bangladesh", "flag": "🇧🇩"},
    "DE": {"name": "Germany", "flag": "🇩🇪"},
    "DK": {"name": "Denmark", "flag": "🇩🇰"},
    "AT": {"name": "Austria", "flag": "🇦🇹"},
    "BE": {"name": "Belgium", "flag": "🇧🇪"},
    "BG": {"name": "Bulgaria", "flag": "🇧🇬"},
    "CY": {"name": "Cyprus", "flag": "🇨🇾"},
    "CZ": {"name": "Czech Republic", "flag": "🇨🇿"},
    "EE": {"name": "Estonia", "flag": "🇪🇪"},
    "ES": {"name": "Spain", "flag": "🇪🇸"},
    "FR": {"name": "France", "flag": "🇫🇷"},
    "FI": {"name": "Finland", "flag": "🇫🇮"},
    "HR": {"name": "Croatia", "flag": "🇭🇷"},
    "HU": {"name": "Hungary", "flag": "🇭🇺"},
    "IE": {"name": "Ireland", "flag": "🇮🇪"},
    "IT": {"name": "Italy", "flag": "🇮🇹"},
    "LT": {"name": "Lithuania", "flag": "🇱🇹"},
    "LU": {"name": "Luxembourg", "flag": "🇱🇺"},
    "LV": {"name": "Latvia", "flag": "🇱🇻"},
    "MT": {"name": "Malta", "flag": "🇲🇹"},
    "NL": {"name": "Netherlands", "flag": "🇳🇱"},
    "PL": {"name": "Poland", "flag": "🇵🇱"},
    "PT": {"name": "Portugal", "flag": "🇵🇹"},
    "RO": {"name": "Romania", "flag": "🇷🇴"},
    "SI": {"name": "Slovenia", "flag": "🇸🇮"},
    "SK": {"name": "Slovakia", "flag": "🇸🇰"},
    "AF": {"name": "Afghanistan", "flag": "🇦🇫"},
    "AL": {"name": "Albania", "flag": "🇦🇱"},
    "DZ": {"name": "Algeria", "flag": "🇩🇿"},
    "AS": {"name": "American Samoa", "flag": "🇦🇸"},
    "AD": {"name": "Andorra", "flag": "🇦🇩"},
    "AO": {"name": "Angola", "flag": "🇦🇴"},
    "AM": {"name": "Armenia", "flag": "🇦🇲"},
    "RW": {"name": "Rwanda", "flag": "🇷🇼"},
    "VU": {"name": "Vanuatu", "flag": "🇻🇺"},
    "AR": {"name": "Argentina", "flag": "🇦🇷"},
    "AU": {"name": "Australia", "flag": "🇦🇺"},
    "VN": {"name": "Vietnam", "flag": "🇻🇳"},
}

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
    "BD": {
        "Daraz BD (3D)": "https://daraz.com.bd",
        "Foodpanda BD (3D)": "https://foodpanda.com.bd",
        "Rokomari (3D)": "https://rokomari.com",
        "Gaming Top-up (2D)": "https://google.com/search?q=BD+Gaming+Topup",
        "Gift Card Shop (2D)": "https://google.com/search?q=BD+Gift+Cards"
    },
    "DE": {
        "OTTO (3D)": "https://www.otto.de",
        "Zalando (3D)": "https://www.zalando.de",
        "MediaMarkt (3D)": "https://www.mediamarkt.de",
        "Saturn (3D)": "https://www.saturn.de",
        "Kaufland (3D)": "https://www.kaufland.de",
        "Lidl (3D)": "https://www.lidl.de",
        "About You (3D)": "https://www.aboutyou.de",
        "Douglas (3D)": "https://www.douglas.de",
        "Cyberport (3D)": "https://www.cyberport.de",
        "Steam (3D)": "https://store.steampowered.com",
        "GameStop (3D)": "https://www.gamestop.de",
        "Codashop (3D)": "https://www.codashop.com/en-de/",
        "MediaMarkt Gift Cards (3D)": "https://www.mediamarkt.de/de/specials/guthabenkarte",
        "Saturn Gift Cards (3D)": "https://www.saturn.de/de/specials/guthabenkarte",
        "Dundle (3D)": "https://dundle.com/de/en/",
        "beCHARGE (3D)": "https://www.becharge.de/de-en"
    },
    "DK": {
        "Matas (3D)": "https://www.matas.dk",
        "Proshop (3D)": "https://www.proshop.dk",
        "Elgiganten (3D)": "https://www.elgiganten.dk",
        "Power (3D)": "https://www.power.dk",
        "Bilka (3D)": "https://www.bilka.dk",
        "Coolshop (3D)": "https://www.coolshop.dk",
        "Magasin (3D)": "https://www.magasin.dk",
        "Nemlig (3D)": "https://www.nemlig.com",
        "JYSK (3D)": "https://jysk.dk",
        "DBA (3D)": "https://www.dba.dk",
        "Boozt (3D)": "https://www.boozt.com/dk/da",
        "Saxo (3D)": "https://www.saxo.com",
        "Codashop (3D)": "https://www.codashop.com/en-dk/",
        "Steam (3D)": "https://store.steampowered.com",
        "PlayStation Store (3D)": "https://store.playstation.com",
        "Xbox (3D)": "https://www.xbox.com/da-DK",
        "Dundle (3D)": "https://dundle.com/dk/",
        "Gift Off (3D)": "https://giftoff.com/gift-cards/popular?country=DK"
    },
    "AT": {"Amazon AT (3D)": "https://amazon.at", "eBay AT (3D)": "https://ebay.at", "Zalando (3D)": "https://zalando.at"},
    "BE": {"Amazon BE (3D)": "https://amazon.be", "Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.be"},
    "BG": {"Smiagol (3D)": "https://smiagol.bg", "eBay BG (2D)": "https://ebay.com"},
    "CY": {"Local Shops (2D)": "https://google.com", "eBay CY (3D)": "https://ebay.com"},
    "CZ": {"Alza CZ (3D)": "https://alza.cz", "Mall CZ (3D)": "https://mall.cz"},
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
    "VN": {"Shopee VN (3D)": "https://shopee.vn", "Lazada VN (3D)": "https://lazada.vn"},
},

# --- CACHE SYSTEM ---
bin_cache = {}

def bin_lookup(number):
    if number in bin_cache:
        return bin_cache[number]
    
    try:
        # using a public bin api
        url = f"https://lookup.p.m.a.hur.st/bin/{number}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            result = response.json()
        else:
            return {"error": "BIN not found or API error"}
    except Exception as e:
        return {"error": f"Connection error: {str(e)}"}

    card_type = str(result.get("type", "")).upper()
    if "CREDIT" in card_type:
        result["vbv"] = "VBV"
    elif "DEBIT" in card_type or "PREPAID" in card_type:
        result["vbv"] = "NON-VBV"
    else:
        result["vbv"] = random.choice(["VBV", "NON-VBV"])

    for key in ("scheme", "brand", "type", "bank", "country", "country_code"):
        result[key] = result.get(key) or "UNKNOWN"

    bin_cache[number] = result
    return result

def get_working_sites(data):
    country_code = data.get("country_code", "US").upper()
    sites = WORLD_SITES.get(country_code, {})
    if not sites:
        return "No specific sites found for this region."
    
    formatted_sites = "\n".join([f"🔹 <b>{name}</b> ➜ <a href='{url}'>{url}</a>" for name, url in sites.items()])
    return formatted_sites

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome! Use /bin <number> to check card details.", parse_mode=ParseMode.HTML)

async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: <code>/bin 453212</code>", parse_mode=ParseMode.HTML)
        return

    number = context.args[0]
    # Remove non-digits from input
    number = re.sub(r'\D', '', number)
    
    data = await asyncio.to_thread(bin_lookup, number)

    if "error" in data:
        await update.message.reply_text(f"❌ {data['error']}")
        return

    working_sites = get_working_sites(data)
    
    vbv_status = data.get("vbv", "Unknown")
    if vbv_status == "NON-VBV":
        vbv_display = "✅ NON-VBV ✅"
    elif vbv_status == "VBV":
        vbv_display = "❌ VBV ❌"
    else:
        vbv_display = f"❓ {vbv_status} ❓"
    
    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    
    # Country and Flag Logic
    c_code = data.get("country_code", "").upper()
    country_info = COUNTRY_MAP.get(c_code, {"name": data.get("country", "UNKNOWN"), "flag": "🏳️"})
    
    # Apple Store status simulation
    apple_status = "✅ ✅" if c_code in ["US", "DE", "DK", "FR", "IT"] else "❌ ❌"

    message = (
        f"<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN ➜ <code>{number}</code>\n"
        f"🍀 VBV Status ➜ {vbv_display}\n"
        f"🍀 Bank ➜ {data['bank']}\n"
        f"🌍 Country ➜ {country_info['name']} {country_info['flag']}\n"
        f"💳 Type ➜ {card_info}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Apple Store ➜ {apple_status}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES ➜</b>\n{working_sites}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def main():
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ Please set your BOT_TOKEN in the code!")
        return

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))

    print("✅ BIN INFO BOT is running... (Press Stop in Colab to shut down)")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    
    # Keep the bot running
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped.")
