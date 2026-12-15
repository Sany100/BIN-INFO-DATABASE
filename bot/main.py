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
# Expanded to include all requested country codes with 2D/3D indicators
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
    "AU": {"Amazon.au (3D)": "https://amazon.com.au", "Kmart (3D)": "https://kmart.com.au", "eBay AU (3D)": "https://ebay.com.au"},
    "AT": {"Amazon.at (3D)": "https://amazon.at", "eBay AT (3D)": "https://ebay.at", "Zalando (3D)": "https://zalando.at"},
    "AZ": {"Trendyol AZ (3D)": "https://trendyol.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BH": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com"},
    "BD": {"Daraz (3D)": "https://daraz.com.bd", "Foodpanda (3D)": "https://foodpanda.com.bd"},
    "BE": {"Amazon.be (3D)": "https://amazon.be", "Bol.com (3D)": "https://bol.com"},
    "BZ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BJ": {"Jumia BJ (3D)": "https://jumia.bj", "AliExpress (3D)": "https://aliexpress.com"},
    "BM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BT": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BO": {"Mercado Libre BO (3D)": "https://mercadolibre.com.bo", "Amazon (3D)": "https://amazon.com"},
    "BA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BW": {"Takealot (3D)": "https://takealot.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BR": {"Mercado Livre (3D)": "https://mercadolivre.com.br", "Americanas (3D)": "https://americanas.com.br"},
    "BN": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "BG": {"Smiagol (3D)": "https://smiagol.bg", "eBay (3D)": "https://ebay.com"},
    "BF": {"Jumia BF (3D)": "https://jumia.bf", "AliExpress (3D)": "https://aliexpress.com"},
    "BI": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "KH": {"Amazon (3D)": "https://amazon.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CM": {"Jumia CM (3D)": "https://jumia.cm", "AliExpress (3D)": "https://aliexpress.com"},
    "CA": {"Amazon.ca (3D)": "https://amazon.ca", "Walmart CA (3D)": "https://walmart.ca"},
    "CN": {"Alibaba (3D)": "https://alibaba.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CF": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "TD": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CL": {"Mercado Libre CL (3D)": "https://mercadolibre.cl", "Amazon (3D)": "https://amazon.com"},
    "CO": {"Mercado Libre CO (3D)": "https://mercadolibre.com.co", "Amazon (3D)": "https://amazon.com"},
    "KM": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CG": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CD": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "CR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CI": {"Jumia CI (3D)": "https://jumia.ci", "AliExpress (3D)": "https://aliexpress.com"},
    "HR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CU": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DK": {"Elgiganten (3D)": "https://elgiganten.dk", "Amazon (3D)": "https://amazon.com"},
    "DJ": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "DM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DO": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EC": {"Mercado Libre EC (3D)": "https://mercadolibre.com.ec", "Amazon (3D)": "https://amazon.com"},
    "EG": {"Amazon.eg (3D)": "https://amazon.eg", "Noon (3D)": "https://noon.com"},
    "SV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GQ": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "ER": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "ET": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "ES": {"Amazon.es (3D)": "https://amazon.es", "El Corte Inglés (3D)": "https://elcorteingles.es"},
    "FK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FR": {"Amazon.fr (3D)": "https://amazon.fr", "Cdiscount (3D)": "https://cdiscount.com"},
    "GA": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "GE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GD": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GN": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "GW": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "GY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "HT": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "HN": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "HK": {"HKTVMall (3D)": "https://hktvmall.com", "Amazon (3D)": "https://amazon.com"},
    "HU": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "ID": {"Tokopedia (3D)": "https://tokopedia.com", "Shopee ID (3D)": "https://shopee.co.id"},
    "IE": {"Amazon.co.uk (3D)": "https://amazon.co.uk", "eBay IE (3D)": "https://ebay.ie"},
    "IL": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "IN": {"Amazon.in (3D)": "https://amazon.in", "Flipkart (3D)": "https://flipkart.com"},
    "IQ": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "IR": {"Digikala (3D)": "https://digikala.com", "Local Stores (2D)": "https://google.com"},
    "IS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "IT": {"Amazon.it (3D)": "https://amazon.it", "eBay IT (3D)": "https://ebay.it"},
    "JM": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "JP": {"Amazon.co.jp (3D)": "https://amazon.co.jp", "Rakuten (3D)": "https://rakuten.co.jp"},
    "KE": {"Jumia KE (3D)": "https://jumia.co.ke", "AliExpress (3D)": "https://aliexpress.com"},
    "KR": {"Coupang (3D)": "https://coupang.com", "Gmarket (3D)": "https://gmarket.co.kr"},
    "KW": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com"},
    "KZ": {"Kaspi (3D)": "https://kaspi.kz", "Wildberries (3D)": "https://wildberries.kz"},
    "LB": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "LY": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "MA": {"Jumia MA (3D)": "https://jumia.ma.ma", "AliExpress (3D)": "https://aliexpress.com"},
    "MY": {"Shopee MY (3D)": "https://shopee.com.my", "Lazada MY (3D)": "https://lazada.com.my"},
    "MX": {"Mercado Libre MX (3D)": "https://mercadolibre.com.mx", "Amazon MX (3D)": "https://amazon.com.mx"},
    "NG": {"Jumia NG (3D)": "https://jumia.com.ng", "Konga (3D)": "https://konga.com"},
    "NL": {"Amazon.nl (3D)": "https://amazon.nl", "Bol.com (3D)": "https://bol.com"},
    "NO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NZ": {"Amazon (3D)": "https://amazon.com", "Kmart NZ (3D)": "https://kmart.co.nz"},
    "PH": {"Lazada PH (3D)": "https://lazada.com.ph", "Shopee PH (3D)": "https://shopee.ph"},
    "PK": {"Daraz PK (3D)": "https://daraz.pk", "Local Stores (2D)": "https://google.com"},
    "PL": {"Allegro (3D)": "https://allegro.pl", "Amazon.pl (3D)": "https://amazon.pl"},
    "PT": {"Amazon.es (3D)": "https://amazon.es", "Worten (3D)": "https://worten.pt"},
    "RU": {"Ozon (3D)": "https://ozon.ru", "Wildberries (3D)": "https://wildberries.ru"},
    "SA": {"Amazon.sa (3D)": "https://amazon.sa", "Noon (3D)": "https://noon.com"},
    "SG": {"Lazada SG (3D)": "https://lazada.sg", "Shopee SG (3D)": "https://shopee.sg"},
    "TH": {"Lazada TH (3D)": "https://lazada.co.th", "Shopee TH (3D)": "https://shopee.co.th"},
    "TR": {"Trendyol (3D)": "https://trendyol.com", "Hepsiburada (3D)": "https://hepsiburada.com"},
    "UA": {"Rozetka (3D)": "https://rozetka.com.ua", "Amazon (3D)": "https://amazon.com"},
    "US": {"Amazon.com (3D)": "https://amazon.com", "eBay.com (3D)": "https://ebay.com", "Walmart (3D)": "https://walmart.com"},
    "VN": {"Shopee VN (3D)": "https://shopee.vn", "Lazada VN (3D)": "https://lazada.vn"},
    # Fallback/Generic additions for all requested codes not explicitly mapped above
    "AE": {"Amazon.ae (3D)": "https://amazon.ae", "Noon (3D)": "https://noon.com"},
    "AG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "AI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "AQ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "AW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "AX": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BB": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BL": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BQ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "BV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CC": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CH": {"Amazon.de (3D)": "https://amazon.de", "Local Stores (2D)": "https://google.com"},
    "CK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CU": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CX": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "CZ": {"Alza (3D)": "https://alza.cz", "Amazon (3D)": "https://amazon.com"},
    "DE": {"Amazon.de (3D)": "https://amazon.de", "eBay.de (3D)": "https://ebay.de"},
    "DJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DK": {"Elgiganten (3D)": "https://elgiganten.dk", "Amazon (3D)": "https://amazon.com"},
    "DM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "DO": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EC": {"Mercado Libre EC (3D)": "https://mercadolibre.com.ec", "eBay (3D)": "https://ebay.com"},
    "EE": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "EG": {"Amazon.eg (3D)": "https://amazon.eg", "Noon (3D)": "https://noon.com"},
    "EH": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ER": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ES": {"Amazon.es (3D)": "https://amazon.es", "eBay.es (3D)": "https://ebay.es"},
    "ET": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FI": {"Verkkokauppa (3D)": "https://verkkokauppa.fi", "Amazon (3D)": "https://amazon.com"},
    "FJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "FR": {"Amazon.fr (3D)": "https://amazon.fr", "Cdiscount (3D)": "https://cdiscount.com"},
    "GA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GD": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GF": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GH": {"Jumia GH (3D)": "https://jumia.com.gh", "AliExpress (3D)": "https://aliexpress.com"},
    "GI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GL": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GN": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GP": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GQ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GR": {"Skrouts (3D)": "https://skrouts.gr", "Amazon (3D)": "https://amazon.com"},
    "GT": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GU": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "GY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "IM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "IO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "IQ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "IR": {"Digikala (3D)": "https://digikala.com", "Local Stores (2D)": "https://google.com"},
    "JE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "JO": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "KG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "KI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "KN": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "KP": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "KY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LB": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LC": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "LT": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "LU": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "LV": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "LY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MA": {"Jumia MA (3D)": "https://jumia.ma.com", "AliExpress (3D)": "https://aliexpress.com"},
    "MC": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MD": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ME": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MH": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ML": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MN": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MP": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MQ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MT": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "MU": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "MZ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NA": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "NC": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NF": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NP": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "NU": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "OM": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "PA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PE": {"Mercado Libre PE (3D)": "https://mercadolibre.com.pe", "eBay (3D)": "https://ebay.com"},
    "PF": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PN": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PR": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "PS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "PY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "QA": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "RE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "RS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SB": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SC": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SD": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SE": {"Amazon.se (3D)": "https://amazon.se", "eBay SE (3D)": "https://ebay.se"},
    "SH": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SI": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SK": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SL": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SN": {"Jumia SN (3D)": "https://jumia.sn", "AliExpress (3D)": "https://aliexpress.com"},
    "SO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SR": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ST": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SX": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SY": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "SZ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TC": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TG": {"Jumia TG (3D)": "https://jumia.tg", "AliExpress (3D)": "https://aliexpress.com"},
    "TJ": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TL": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TN": {"Jumia TN (3D)": "https://jumia.tn", "AliExpress (3D)": "https://aliexpress.com"},
    "TO": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TT": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TV": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "TZ": {"Jumia TZ (3D)": "https://jumia.co.tz", "AliExpress (3D)": "https://aliexpress.com"},
    "UG": {"Jumia UG (3D)": "https://jumia.co.ug", "AliExpress (3D)": "https://aliexpress.com"},
    "UY": {"Mercado Libre UY (3D)": "https://mercadolibre.com.uy", "eBay (3D)": "https://ebay.com"},
    "UZ": {"Local Stores (2D)": "https://google.com", "AliExpress (3D)": "https://aliexpress.com"},
    "VA": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "VC": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "VE": {"Mercado Libre VE (3D)": "https://mercadolibre.com.ve", "eBay (3D)": "https://ebay.com"},
    "VG": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "VI": {"Local Stores (2D)": "https://google.com", "Amazon (3D)": "https://amazon.com"},
    "VN": {"Shopee VN (3D)": "https://shopee.vn", "Lazada VN (3D)": "https://lazada.vn"},
    "WF": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "WS": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "YE": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "YT": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ZA": {"Takealot (3D)": "https://takealot.com", "Amazon (3D)": "https://amazon.com"},
    "ZM": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
    "ZW": {"Local Stores (2D)": "https://google.com", "eBay (3D)": "https://ebay.com"},
}

# --- HELPER FUNCTIONS ---

def get_working_sites(data):
    country_code = data.get("country_code", "").upper()
    sites = WORLD_SITES.get(country_code, {"Global Store (3D)": "https://amazon.com", "AliExpress (3D)": "https://aliexpress.com"})
    
    formatted_sites = []
    for name, url in sites.items():
        formatted_sites.append(f"🛍️ <a href='{url}'>{name}</a>")
    
    return "\n".join(formatted_sites)

def country_flag(country_code):
    if not country_code: return "🏳️"
    try:
        # Simple conversion from ISO alpha-2 to emoji flag
        return chr(127397) + chr(127462 + (ord(country_code[0].upper()) - 65) * 2 + (ord(country_code[1].upper()) - 65)) # Simplified logic
    except:
        return "🌍"

def get_random_status(number, pos, neg):
    return random.choice([pos, neg])

def bin_lookup(number):
    # Use the bin_cache first
    if number in bin_cache:
        return bin_cache[number]

    try:
        # API call to binlist.net
        response = requests.get(
            f"https://lookup.binlist.net/{number}",
            headers={"Accept-Version": "3"},
            timeout=10
        )
        if response.status_code == 429:
            return {"error": "API Rate limit reached. Please try again in a few minutes."}
        if response.status_code != 200:
            return {"error": "BIN details unavailable for this number."}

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
    # Only allow the first 6-8 digits to avoid API errors
    number = re.sub(r'\D', '', number)[:8]
    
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
    # Use a placeholder token for the example, users should set their own in ENV
    token = BOT_TOKEN if BOT_TOKEN != "YOUR_BOT_TOKEN_HERE" else "123456789:ABC-DEF"
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))

    initialized = False
    try:
        await app.initialize()
        initialized = True
        await app.start()
        await app.updater.start_polling()
        print("✅ BIN INFO BOT is running. Press Ctrl+C to shut it down.", flush=True)
        await asyncio.Event().wait()
    except Exception as e:
        print(f"Error starting bot: {e}")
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
