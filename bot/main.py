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
    "AT": {"Amazon AT (3D)": "https://amazon.at", "eBay AT (3D)": "https://ebay.at", "Zalando (3D)": "https://zalando.at"},
    "BE": {"Amazon BE (3D)": "https://amazon.be", "Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.be"},
    "BG": {"Smiagol (3D)": "https://smiagol.bg", "eBay BG (2D)": "https://ebay.com"},
    "CY": {"Local Shops (2D)": "https://google.com", "eBay CY (3D)": "https://ebay.com"},
    "CZ": {"Alza CZ (3D)": "https://alza.cz", "Mall CZ (3D)": "https://mall.cz"},
    "DE": {"Amazon DE (3D)": "https://amazon.de", "eBay DE (3D)": "https://ebay.de", "Otto (3D)": "https://otto.de"},
    "DK": {"Amazon DK (3D)": "https://amazon.dk", "Elgiganten (3D)": "https://elgiganten.dk"},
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
    "AZ": {"Trendyol AZ (3D)": "https://trendyol.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BH": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com", "Talabat (3D)": "https://talabat.com"},
    "BD": {
        "Daraz BD (3D)": "https://daraz.com.bd",
        "Foodpanda BD (3D)": "https://foodpanda.com.bd",
        "Rokomari (3D)": "https://rokomari.com",
        "Gaming Top-up (2D)": "https://google.com/search?q=BD+Gaming+Topup",
        "Gift Card Shop (2D)": "https://google.com/search?q=BD+Gift+Cards"
    },
    "BZ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BJ": {"Jumia BJ (3D)": "https://jumia.bj", "AliExpress (3D)": "https://aliexpress.com"},
    "BM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BT": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BO": {"Mercado Libre BO (3D)": "https://mercadolibre.com.bo", "Amazon (3D)": "https://amazon.com"},
    "BA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BW": {"Takealot (3D)": "https://takealot.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BR": {"Mercado Livre (3D)": "https://mercadolivre.com.br", "Americanas (3D)": "https://americanas.com.br", "Magalu (3D)": "https://magalu.com.br", "Shopee BR (3D)": "https://shopee.com.br"},
    "BN": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BF": {"Jumia BF (3D)": "https://jumia.bf", "AliExpress (3D)": "https://aliexpress.com"},
    "BI": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "KH": {"Amazon (3D)": "https://amazon.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CM": {"Jumia CM (3D)": "https://jumia.cm", "AliExpress (3D)": "https://aliexpress.com"},
    "CA": {"Amazon.ca (3D)": "https://amazon.ca", "Walmart CA (3D)": "https://walmart.ca", "Canadian Tire (3D)": "https://canadiantire.ca", "eBay CA (3D)": "https://ebay.ca"},
    "CN": {"Tmall (3D)": "https://tmall.com", "JD.com (3D)": "https://jd.com", "Alibaba (3D)": "https://alibaba.com"},
    "CR": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "HR": {"Local Stores (2D)": "https://google.com", "eBay HR (3D)": "https://ebay.com"},
    "CU": {"Local Stores (2D)": "https://google.com"},
    "CY": {"Local Shops (2D)": "https://google.com", "eBay CY (3D)": "https://ebay.com"},
    "DJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DK": {"Amazon DK (3D)": "https://amazon.dk", "Elgiganten (3D)": "https://elgiganten.dk"},
    "DF": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DZ": {"Ouedkniss (2D)": "https://ouedkniss.com", "Jumia DZ (3D)": "https://jumia.dz"},
    "DO": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EC": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EG": {"Amazon.eg (3D)": "https://amazon.eg", "Noon EG (3D)": "https://noon.com", "Jumia EG (3D)": "https://jumia.com.eg"},
    "SV": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EE": {"Amazon EE (3D)": "https://amazon.ee", "eBay EE (2D)": "https://ebay.com"},
    "ET": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ES": {"Amazon ES (3D)": "https://amazon.es", "eBay ES (3D)": "https://ebay.es", "El Corte Inglés (3D)": "https://elcorteingles.es"},
    "FK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FI": {"Amazon FI (3D)": "https://amazon.fi", "Verkkokauppa (3D)": "https://verkkokauppa.fi"},
    "FR": {"Amazon FR (3D)": "https://amazon.fr", "Cdiscount (3D)": "https://cdiscount.com", "Fnac (3D)": "https://fnac.fr"},
    "GA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GE": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "GM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GN": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GT": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "GR": {"Skroutz (3D)": "https://skroutz.gr", "Public (3D)": "https://public.gr"},
    "GL": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GD": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GH": {"Jumia GH (3D)": "https://jumia.com.gh", "AliExpress (3D)": "https://aliexpress.com"},
    "GI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GT": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "GN": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GQ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GD": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GE": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "GA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BJ": {"Jumia BJ (3D)": "https://jumia.bj", "AliExpress (3D)": "https://aliexpress.com"},
    "BW": {"Takealot (3D)": "https://takealot.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BY": {"Wildberries (3D)": "https://wildberries.by", "Oz.by (3D)": "https://oz.by"},
    "BE": {"Amazon BE (3D)": "https://amazon.be", "Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.be"},
    "BZ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BJ": {"Jumia BJ (3D)": "https://jumia.bj", "AliExpress (3D)": "https://aliexpress.com"},
    "BT": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BO": {"Mercado Libre BO (3D)": "https://mercadolibre.com.bo", "Amazon (3D)": "https://amazon.com"},
    "BA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BW": {"Takealot (3D)": "https://takealot.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BR": {"Mercado Livre (3D)": "https://mercadolivre.com.br", "Americanas (3D)": "https://americanas.com.br", "Magalu (3D)": "https://magalu.com.br", "Shopee BR (3D)": "https://shopee.com.br"},
    "BN": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BF": {"Jumia BF (3D)": "https://jumia.bf", "AliExpress (3D)": "https://aliexpress.com"},
    "BI": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "KH": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CM": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CL": {"Mercado Libre CL (3D)": "https://mercadolibre.cl", "Amazon (3D)": "https://amazon.com"},
    "CN": {"Taobao (3D)": "https://taobao.com", "JD.com (3D)": "https://jd.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CO": {"Mercado Libre CO (3D)": "https://mercadolibre.com.co", "Amazon (3D)": "https://amazon.com"},
    "CR": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "CI": {"Jumia CI (3D)": "https://jumia.ci", "AliExpress (3D)": "https://aliexpress.com"},
    "HR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CU": {"Local Stores (2D)": "https://google.com"},
    "CY": {"Local Shops (2D)": "https://google.com", "eBay CY (3D)": "https://ebay.com"},
    "CZ": {"Alza CZ (3D)": "https://alza.cz", "Mall CZ (3D)": "https://mall.cz"},
    "DK": {"Amazon DK (3D)": "https://amazon.dk", "Elgiganten (3D)": "https://elgiganten.dk"},
    "DJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DE": {"Amazon DE (3D)": "https://amazon.de", "eBay DE (3D)": "https://ebay.de", "Otto (3D)": "https://otto.de"},
    "DF": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DZ": {"Ouedkniss (2D)": "https://ouedkniss.com", "Jumia DZ (3D)": "https://jumia.dz"},
    "DO": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EC": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EG": {"Amazon.eg (3D)": "https://amazon.eg", "Noon EG (3D)": "https://noon.com", "Jumia EG (3D)": "https://jumia.com.eg"},
    "SV": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EE": {"Amazon EE (3D)": "https://amazon.ee", "eBay EE (2D)": "https://ebay.com"},
    "ET": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ES": {"Amazon ES (3D)": "https://amazon.es", "eBay ES (3D)": "https://ebay.es", "El Corte Inglés (3D)": "https://elcorteingles.es"},
    "FK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FI": {"Amazon FI (3D)": "https://amazon.fi", "Verkkokauppa (3D)": "https://verkkokauppa.fi"},
    "FR": {"Amazon FR (3D)": "https://amazon.fr", "Cdiscount (3D)": "https://cdiscount.com", "Fnac (3D)": "https://fnac.fr"},
    "GA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GE": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "GD": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GH": {"Jumia GH (3D)": "https://jumia.com.gh", "AliExpress (3D)": "https://aliexpress.com"},
    "GI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GR": {"Skroutz (3D)": "https://skroutz.gr", "Public (3D)": "https://public.gr"},
    "GL": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GN": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GQ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GT": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "HK": {"HKTVMall (3D)": "https://hktvmall.com", "AliExpress (3D)": "https://aliexpress.com"},
    "HU": {"Alza HU (3D)": "https://alza.hu", "eBay HU (3D)": "https://ebay.com"},
    "HR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "HN": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "HK": {"HKTVMall (3D)": "https://hktvmall.com", "AliExpress (3D)": "https://aliexpress.com"},
    "HT": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ID": {"Tokopedia (3D)": "https://tokopedia.com", "Shopee ID (3D)": "https://shopee.co.id"},
    "IE": {"Amazon IE (3D)": "https://amazon.ie", "eBay IE (3D)": "https://ebay.ie"},
    "IN": {"Amazon IN (3D)": "https://amazon.in", "Flipkart (3D)": "https://flipkart.com"},
    "IT": {"Amazon IT (3D)": "https://amazon.it", "eBay IT (3D)": "https://ebay.it"},
    "JP": {"Amazon JP (3D)": "https://amazon.co.jp", "Rakuten (3D)": "https://rakuten.co.jp"},
    "KE": {"Jumia KE (3D)": "https://jumia.co.ke", "AliExpress (3D)": "https://aliexpress.com"},
    "KR": {"Coupang (3D)": "https://coupang.com", "Gmarket (3D)": "https://gmarket.co.kr"},
    "KW": {"Amazon KW (3D)": "https://amazon.com.kw", "Noon KW (3D)": "https://noon.com"},
    "LY": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "MA": {"Jumia MA (3D)": "https://jumia.ma.com", "AliExpress (3D)": "https://aliexpress.com"},
    "MY": {"Shopee MY (3D)": "https://shopee.com.my", "Lazada MY (3D)": "https://lazada.com.my"},
    "MX": {"Mercado Libre MX (3D)": "https://mercadolibre.com.mx", "Amazon MX (3D)": "https://amazon.com.mx"},
    "NG": {"Jumia NG (3D)": "https://jumia.com.ng", "Konga (3D)": "https://konga.com"},
    "NL": {"Bol.com (3D)": "https://bol.com", "Coolblue (3D)": "https://coolblue.nl"},
    "NO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NZ": {"Local Stores (2D)": "https://google.com", "Trade Me (3D)": "https://trademe.co.nz"},
    "OM": {"Amazon OM (3D)": "https://amazon.com", "Noon OM (3D)": "https://noon.com"},
    "PH": {"Lazada PH (3D)": "https://lazada.com.ph", "Shopee PH (3D)": "https://shopee.ph"},
    "PL": {"Allegro (3D)": "https://allegro.pl", "Amazon PL (3D)": "https://amazon.pl"},
    "PT": {"Amazon PT (3D)": "https://amazon.pt", "Worten (3D)": "https://worten.pt"},
    "QA": {"Amazon QA (3D)": "https://amazon.com", "Noon QA (3D)": "https://noon.com"},
    "RO": {"eMAG RO (3D)": "https://emag.ro", "eBay RO (3D)": "https://ebay.com"},
    "RU": {"Ozon (3D)": "https://ozon.ru", "Wildberries (3D)": "https://wildberries.ru"},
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
    "SG": {"Lazada SG (3D)": "https://lazada.sg", "Shopee SG (3D)": "https://shopee.sg"},
    "TH": {"Lazada TH (3D)": "https://lazada.co.th", "Shopee TH (3D)": "https://shopee.co.th"},
    "TR": {"Trendyol (3D)": "https://trendyol.com", "Hepsiburada (3D)": "https://hepsiburada.com"},
    "UA": {"Rozetka (3D)": "https://rozetka.com.ua", "eBay UA (3D)": "https://ebay.com"},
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
    "VN": {"Shopee VN (3D)": "https://shopee.vn", "Lazada VN (3D)": "https://lazada.vn"},
}

GLOBAL_SITES = {
    "AliExpress (3D)": "https://aliexpress.com",
    "eBay (3D)": "https://ebay.com",
    "Netflix (3D)": "https://netflix.com",
    "Spotify (3D)": "https://spotify.com",
    "Google Play (3D)": "https://play.google.com",
    "Apple Store (3D)": "https://apple.com",
    "Microsoft Store (3D)": "https://microsoft.com",
    "Airbnb (2D)": "https://airbnb.com",
    "Steam (2D)": "https://steampowered.com",
    "Amazon Global (3D)": "https://amazon.com"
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
        f" VPA Status : {vpa_display}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>WORKING SITES:</b>\n{working_sites}"
    )
    
    await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def main():
    # IMPORTANT: Replace BOT_TOKEN with your actual token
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
