import os
import asyncio
import re
import random
import nest_asyncio
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode

# Apply nest_asyncio for environments like Colab/Jupyter
nest_asyncio.apply()

# Token input - Replace 'YOUR_BOT_TOKEN_HERE' with your actual token or set as environment variable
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
}

GLOBAL_SITES = {
    "AliExpress (3D)": "https://aliexpress.com",
    "eBay (3D)": "https://ebay.com",
    "Netflix (3D)": "https://netflix.com",
    "Spotify (3D)": "https://spotify.com",
    "Google Play (3D)": "https://play.google.com",
    "Microsoft Store (3D)": "https://microsoft.com",
    "Airbnb (2D)": "https://airbnb.com",
    "Steam (2D)": "https://steampowered.com",
    "Amazon Global (3D)": "https://amazon.com"
}

# Countries/markets with an official Apple-operated retail store.
# Based on Apple's official retail store locator and retail entity information.
APPLE_STORE_COUNTRIES = {
    "US", "CA", "MX", "BR",
    "AU", "CN", "HK", "JP", "SG", "KR", "TW", "MO", "TH", "MY", "IN",
    "AT", "BE", "FR", "DE", "IT", "NL", "ES", "SE", "CH", "TR", "AE", "GB"
}

def get_flag_emoji(country_code):
    if not country_code or len(country_code) != 2:
        return "🏳️"
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in country_code.upper())

def get_random_status(number, pos, neg):
    return random.choice([pos, neg])

def get_working_sites(data):
    country_code = data.get("country_code", "").upper()
    local_sites = WORLD_SITES.get(country_code, {})

    local_formatted = []
    for name, url in local_sites.items():
        local_formatted.append(f"<b>{name}</b> ➜ {url}")

    global_formatted = []
    for name, url in GLOBAL_SITES.items():
        global_formatted.append(f"<b>{name}</b> ➜ {url}")

    local_text = "\n".join(local_formatted) if local_formatted else "No local sites available."
    global_text = "\n".join(global_formatted)

    return f"📍 <b>LOCAL SITES:</b>\n{local_text}\n\n🌐 <b>GLOBAL SITES:</b>\n{global_text}"

def _fetch_bin_provider(provider, number):
    """Fetch one BIN metadata record. Never sends a full card number."""
    urls = {
        "cardbincheck": f"https://cardbincheck.com/api/bin/{number}",
        "binlist.io": f"https://binlist.io/lookup/{number}/",
        # binlist.net is a low-quota backup (documented public limit: 5/hour).
        # It is called only when the first two providers leave key fields missing.
        "binlist.net": f"https://lookup.binlist.net/{number}",
    }
    headers = {
        "Accept": "application/json",
        "User-Agent": "SANY-BIN-INFO-BOT/1.2",
    }
    if provider == "binlist.net":
        headers["Accept-Version"] = "3"
    try:
        response = requests.get(urls[provider], headers=headers, timeout=8)
        if response.status_code != 200:
            return provider, None, response.status_code
        payload = response.json()

        if provider == "cardbincheck":
            if payload.get("success") is not True:
                return provider, None, response.status_code
            info = payload.get("data") or {}
            result = {
                "scheme": info.get("scheme"),
                "brand": info.get("segment"),
                "type": info.get("funding"),
                "bank": info.get("issuer"),
                "country": info.get("country_name"),
                "country_code": info.get("country_code"),
            }
        elif provider == "binlist.io":
            if payload.get("success") is not True:
                return provider, None, response.status_code
            country = payload.get("country") or {}
            bank = payload.get("bank") or {}
            result = {
                "scheme": payload.get("scheme"),
                "brand": payload.get("category"),
                "type": payload.get("type"),
                "bank": bank.get("name"),
                "country": country.get("name"),
                "country_code": country.get("alpha2"),
            }
        else:
            country = payload.get("country") or {}
            bank = payload.get("bank") or {}
            result = {
                "scheme": payload.get("scheme"),
                "brand": payload.get("brand"),
                "type": payload.get("type"),
                "bank": bank.get("name"),
                "country": country.get("name"),
                "country_code": country.get("alpha2"),
            }

        unknown = {"", "unknown", "not available", "null", "none"}
        for key, value in list(result.items()):
            if isinstance(value, str) and value.strip().lower() in unknown:
                result[key] = None
            elif isinstance(value, str):
                result[key] = value.strip()
        if not any(result.get(k) for k in ("scheme", "type", "bank", "country", "country_code")):
            return provider, None, response.status_code
        if result.get("country_code"):
            result["country_code"] = result["country_code"].upper()
        return provider, result, response.status_code
    except (requests.exceptions.RequestException, ValueError, TypeError):
        return provider, None, None


def _merge_provider_results(records):
    """Merge field-by-field; conflicting single-source values are not guessed."""
    merged = {}
    conflicts = []
    for field in ("scheme", "brand", "type", "bank", "country", "country_code"):
        values = {}
        for provider, record in records:
            value = record.get(field)
            if value:
                normalized = value.strip().casefold()
                values.setdefault(normalized, {"value": value, "count": 0, "providers": []})
                values[normalized]["count"] += 1
                values[normalized]["providers"].append(provider)
        if not values:
            merged[field] = "UNKNOWN"
            continue
        ranked = sorted(values.values(), key=lambda item: item["count"], reverse=True)
        if len(ranked) > 1 and ranked[0]["count"] == ranked[1]["count"]:
            merged[field] = "UNKNOWN"
            conflicts.append(field)
        else:
            merged[field] = ranked[0]["value"]
    merged["data_conflicts"] = conflicts
    merged["data_sources"] = [provider for provider, _ in records]
    return merged


def bin_lookup(number):
    number = str(number).strip()
    if not re.fullmatch(r"\d{6,8}", number):
        return {"error": "Enter a valid 6-8 digit BIN/IIN."}

    if number in bin_cache:
        return bin_cache[number]

    # Query the two higher-quota providers concurrently.
    primary_providers = ("cardbincheck", "binlist.io")
    records = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(_fetch_bin_provider, provider, number)
                   for provider in primary_providers]
        for future in as_completed(futures):
            provider, record, status = future.result()
            if record:
                records.append((provider, record))

    # Use binlist.net only as a scarce-quota backup when core metadata is absent.
    # Bank/issuer is a core field too: query the low-quota third provider
    # whenever the first two providers omit it or disagree about it.
    core_fields = ("scheme", "type", "bank", "country", "country_code")
    current = _merge_provider_results(records) if records else {}
    missing_core = not records or any(
        not current.get(field) or current.get(field) == "UNKNOWN"
        for field in core_fields
    )
    if missing_core:
        provider, record, status = _fetch_bin_provider("binlist.net", number)
        if record:
            records.append((provider, record))

    if not records:
        return {"error": "All BIN databases failed, were rate-limited, or did not contain this BIN. Please try again later."}

    result = _merge_provider_results(records)
    for key in ("scheme", "brand", "type", "bank", "country", "country_code"):
        result[key] = result.get(key) or "UNKNOWN"

    # BIN databases do not verify cardholder authentication/security status.
    result.update({
        "vbv": "Not verifiable from BIN",
    })
    bin_cache[number] = result
    return result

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
    vbv_display = f"✅ {vbv_status} ✅" if "Non-VBV" in vbv_status else f"❌ {vbv_status} ❌"
    
    card_info = ", ".join(item.upper() for item in [data["scheme"], data["brand"], data["type"]] if item and item.upper() != "UNKNOWN") or "UNKNOWN"
    flag = get_flag_emoji(data["country_code"])

    country_code = data.get("country_code", "").upper()
    apple_store_status = "✅" if country_code in APPLE_STORE_COUNTRIES else "❌"

    message = (
        f"<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN ➜ <code>{number}</code>\n"
        f"🍀 VBV Status ➜ VBV Status: {vbv_display}\n"
        f"🍀 Bank ➜ {data['bank']}\n"
        f"🌍 Country ➜ {data['country']} {flag}\n"
        f"💳 Type ➜ {card_info}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Apple Store ➜ {apple_store_status}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES ➜</b>\n{working_sites}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def main():
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("Please set the BOT_TOKEN in the code or as an environment variable.")
        return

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
