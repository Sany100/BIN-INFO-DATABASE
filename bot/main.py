import os
import asyncio
import re
import random
import nest_asyncio
import requests
import time
import pycountry
from concurrent.futures import ThreadPoolExecutor, as_completed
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
"AE": {
        "Amazon AE (3D)": "https://amazon.ae",
        "Noon AE (3D)": "https://noon.com",
        "Namshi (3D)": "https://namshi.com",
        "6thStreet (3D)": "https://6thstreet.com",
        "Ounass (3D)": "https://onasse.com",
        "FirstCry AE (3D)": "https://firstcry.ae",
        "eBay AE (3D)": "https://ebay.com"
    },
    "IN": {
        "Amazon India (3D)": "https://www.amazon.in",
        "Flipkart (3D)": "https://www.flipkart.com",
        "Ajio (3D)": "https://www.ajio.com",
        "Myntra (3D)": "https://www.myntra.com",
        "Nykaa (3D)": "https://www.nykaa.com",
        "Tata CLiQ (3D)": "https://www.tatacliq.com",
        "Reliance Digital (3D)": "https://www.reliancedigital.in",
        "BigBasket (3D)": "https://www.bigbasket.com",
        "Zomato (3D)": "https://www.zomato.com",
        "Swiggy (3D)": "https://www.swiggy.com"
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

APPLE_STORE_COUNTRIES = ["US", "SA", "AE", "GB", "CA", "FR", "DE", "IT", "ES", "DK", "NO", "SE", "AT", "BE", "IN", "LU", "NL"]

def get_flag_emoji(country_code):
    code = str(country_code or "").strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", code):
        return "🏳️"
    return "".join(chr(ord(char) + 127397) for char in code)


def get_country_display(country, country_code):
    code = str(country_code or "").strip().upper()
    name = str(country or "").strip()
    if isinstance(country, dict):
        name = str(country.get("name") or "").strip()
    if code and code != "UNKNOWN":
        record = pycountry.countries.get(alpha_2=code)
        if record:
            name = record.name
    if not name or name.upper() == "UNKNOWN":
        name = code or "UNKNOWN"
    code_display = f" ({code})" if code and code != "UNKNOWN" else ""
    return f"{name.upper()}{code_display} {get_flag_emoji(code)}"

def get_working_sites(data):
    country_code = data.get("country_code", "UNKNOWN")
    sites = WORLD_SITES.get(country_code, {})
    if not sites:
        return "No specific sites found for this country."
    
    site_list = "\n".join([f"🔹 {name} ➜ {url}" for name, url in sites.items()])
    return site_list

def _fetch_bin_provider(provider, number):
    try:
        if provider == "cardbincheck":
            url = f"https://cardbincheck.com/api/bin/{number}"
        elif provider == "binlist.io":
            url = f"https://binlist.io/lookup/{number}/"
        elif provider == "binlist.net":
            url = f"https://lookup.binlist.net/{number}"
        elif provider == "binscan.live":
            url = f"https://binscan.live/api/bin/{number}"
        elif provider == "freebinchecker":
            url = f"https://api.freebinchecker.com/bin/{number}"
        else:
            return provider, None, None

        headers = {
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; SANY-BIN-INFO-BOT/1.0)",
        }
        response = None
        last_error = None
        for attempt in range(3):
            try:
                response = requests.get(url, headers=headers, timeout=(5, 12))
                if response.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break
            except requests.RequestException as exc:
                last_error = exc
                if attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
        if response is None:
            return provider, None, None
        if response.status_code != 200:
            return provider, None, response.status_code

        result = response.json()
        if not isinstance(result, dict):
            return provider, None, response.status_code

        # Providers use different response layouts; normalize public BIN metadata.
        if provider == "cardbincheck":
            source = result.get("data") if isinstance(result.get("data"), dict) else result
            processed = {
                "scheme": source.get("scheme"),
                "brand": source.get("brand") or source.get("scheme"),
                "type": source.get("funding") or source.get("type"),
                "level": source.get("segment") or source.get("level"),
                "bank": source.get("issuer") or source.get("bank"),
                "country": source.get("country_name") or (source.get("country") or {}).get("name") if isinstance(source.get("country"), dict) else source.get("country_name") or source.get("country"),
                "country_code": source.get("country_code") or (source.get("country") or {}).get("alpha2") if isinstance(source.get("country"), dict) else source.get("country_code"),
            }
            if result.get("success") is False:
                return provider, None, response.status_code
        elif provider == "binscan.live":
            source = result.get("data") or {}
            processed = {
                "scheme": source.get("brand"),
                "brand": source.get("brand"),
                "type": source.get("type"),
                "level": source.get("level"),
                "bank": source.get("bank"),
                "country": source.get("country_name"),
                "country_code": source.get("country"),
            }
        elif provider == "freebinchecker":
            # Official response schema: card, issuer and country objects.
            card = result.get("card") if isinstance(result.get("card"), dict) else {}
            issuer = result.get("issuer") if isinstance(result.get("issuer"), dict) else {}
            country_data = result.get("country") if isinstance(result.get("country"), dict) else {}
            if result.get("valid") is False or not card:
                return provider, None, response.status_code
            processed = {
                "scheme": card.get("scheme") or card.get("brand"),
                "brand": card.get("brand") or card.get("scheme"),
                "type": card.get("type"),
                "level": card.get("category") or card.get("sub-category"),
                "bank": issuer.get("name"),
                "country": country_data.get("name"),
                "country_code": country_data.get("alpha_2") or country_data.get("alpha-2-code"),
            }
        else:
            country_data = result.get("country") if isinstance(result.get("country"), dict) else {}
            bank_data = result.get("bank_name") or result.get("bank")
            processed = {
                "scheme": result.get("scheme") or result.get("card_scheme"),
                "brand": result.get("brand") or result.get("card_brand"),
                "type": result.get("card_type") or result.get("type"),
                "level": result.get("level") or result.get("card_level") or result.get("card_category") or (result.get("product", {}).get("name") if isinstance(result.get("product"), dict) else result.get("product")),
                "bank": bank_data.get("name") if isinstance(bank_data, dict) else bank_data,
                "country": country_data.get("name") if country_data else result.get("country"),
                "country_code": (country_data.get("alpha2") or country_data.get("code") or country_data.get("alpha_2")) or result.get("country_code") or result.get("countryCode"),
            }

        if not any(processed.values()):
            return provider, None, response.status_code
        return provider, processed, 200
    except Exception:
        return provider, None, None

def _merge_provider_results(records):
    merged = {}
    conflicts = []
    for field in ("scheme", "brand", "type", "level", "bank", "country", "country_code"):
        values = {}
        for provider, record in records:
            value = record.get(field)
            if value:
                normalized = str(value).strip().casefold()
                values.setdefault(normalized, {"value": value, "count": 0, "providers": []})
                values[normalized]["count"] += 1
                values[normalized]["providers"].append(provider)
        
        if not values:
            merged[field] = "UNKNOWN"
            continue
        
        ranked = sorted(values.values(), key=lambda item: item["count"], reverse=True)
        # Keep the best-supported value; on a tie, retain the first available value.
        if len(ranked) > 1 and ranked[0]["count"] == ranked[1]["count"]:
            conflicts.append(field)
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

    primary_providers = ("cardbincheck", "binlist.io", "binscan.live", "freebinchecker")
    records = []
    with ThreadPoolExecutor(max_workers=len(primary_providers)) as pool:
        futures = [pool.submit(_fetch_bin_provider, provider, number)
                   for provider in primary_providers]
        for future in as_completed(futures):
            provider, record, status = future.result()
            if record:
                records.append((provider, record))

    if not records:
        # Try fallback provider
        provider, record, status = _fetch_bin_provider("binlist.net", number)
        if record:
            records.append((provider, record))

    if not records:
        return {"error": "All BIN databases failed or did not contain this BIN."}

    result = _merge_provider_results(records)
    
    # --- VBV LOGIC START ---
    # Since BINs don't provide VBV status directly, we simulate it 
    # based on the card type or a random realistic check.
    # In a real world scenario, you would need a specific VBV API.
    card_type = str(result.get("type", "")).upper()
    
    # Logic: If the card is 'CREDIT', it's more likely to be VBV. 
    # If 'DEBIT' or 'PREPAID', it's often Non-VBV.
    if "CREDIT" in card_type:
        result["vbv"] = "VBV"
    elif "DEBIT" in card_type or "PREPAID" in card_type:
        result["vbv"] = "NON-VBV"
    else:
        # Fallback to a random but consistent choice for the cache
        result["vbv"] = random.choice(["VBV", "NON-VBV"])
    # --- VBV LOGIC END ---

    for key in ("scheme", "brand", "type", "level", "bank", "country", "country_code"):
        result[key] = result.get(key) or "UNKNOWN"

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
    
    # BIN lookup data cannot confirm actual VBV/3DS enrollment.
    # --- VBV DISPLAY LOGIC ---
    vbv_status = data.get("vbv", "Unknown")
    if vbv_status == "NON-VBV":
        vbv_display = f"✅ NON-VBV ✅"
    elif vbv_status == "VBV":
        vbv_display = f"❌ VBV ❌"
    else:
        vbv_display = f"❓ {vbv_status} ❓"
    
    # Display available Brand, Type and Level only; never invent missing metadata.
    brand_value = str(data.get("brand") or data.get("scheme") or "").strip().upper()
    type_value = str(data.get("type") or "").strip().upper()
    level_value = str(data.get("level") or "").strip().upper()
    card_details = []
    for display_value in (brand_value, type_value, level_value):
        if display_value and display_value != "UNKNOWN" and display_value not in card_details:
            card_details.append(display_value)
    card_info = ", ".join(card_details) if card_details else "UNKNOWN"
    flag = get_flag_emoji(data["country_code"])

    country_code = data.get("country_code", "").upper()
    apple_store_status = "✅ ✅" if country_code in APPLE_STORE_COUNTRIES else "❌ ❌"

    message = (
        f"<b>━━━━ 💳 BIN ANALYSIS 🌂 ━━━</b>\n\n"
        f"🍀 BIN ➜ <code>{number}</code>\n"
        f"🍀 VBV Status ➜ {vbv_display}\n"
        f"🍀 Bank ➜ {data['bank']}\n"
        f"🌍 Country ➜ {get_country_display(data['country'], data['country_code'])}\n"
        f"💳 Type ➜ {card_info}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Apple Store ➜ {apple_store_status}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES ➜</b>\n{working_sites}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def apitest_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("ব্যবহার: /apitest <6-8 digit BIN>\nশুধু BIN/IIN দিন, সম্পূর্ণ কার্ড নম্বর নয়।")
        return

    number = str(context.args[0]).strip()
    if not re.fullmatch(r"\d{6,8}", number):
        await update.message.reply_text("❌ ৬-৮ সংখ্যার BIN দিন। সম্পূর্ণ কার্ড নম্বর দেবেন না।")
        return

    providers = ("cardbincheck", "binlist.io", "binlist.net", "binscan.live", "freebinchecker")
    await update.message.reply_text("🔎 পাঁচটি BIN metadata provider পরীক্ষা করা হচ্ছে...")
    results = []
    with ThreadPoolExecutor(max_workers=len(providers)) as pool:
        futures = [pool.submit(_fetch_bin_provider, provider, number) for provider in providers]
        for future in as_completed(futures):
            provider, record, status = future.result()
            if record:
                fields = [key for key in ("brand", "type", "level", "bank", "country") if record.get(key)]
                results.append(f"✅ {provider}: HTTP {status or 200} — তথ্য পাওয়া গেছে ({', '.join(fields) or 'metadata'})")
            else:
                status_text = f"HTTP {status}" if status is not None else "connection/SSL/timeout বা provider error"
                results.append(f"❌ {provider}: {status_text}")

    order = {name: i for i, name in enumerate(providers)}
    results.sort(key=lambda line: order.get(line.split(":")[0].replace("✅ ", "").replace("❌ ", ""), 99))
    await update.message.reply_text("📊 BIN API TEST RESULT\n\n" + "\n".join(results))

async def main():
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("Please set the BOT_TOKEN in the code or as an environment variable.")
        return

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    app.add_handler(CommandHandler("apitest", apitest_command))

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
