import asyncio
import os
import re

import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

BINLIST_URL = "https://lookup.binlist.net/"


def country_flag(code: str) -> str:
    if not code or len(code) != 2:
        return "🌍"
    try:
        return "".join(chr(ord(char.upper()) + 127397) for char in code)
    except Exception:
        return "🌍"


def bin_lookup(value: str) -> dict:
    number = re.sub(r"\D", "", value)
    if len(number) not in (6, 8):
        return {"error": "Enter a 6- or 8-digit BIN/IIN."}

    try:
        response = requests.get(
            f"{BINLIST_URL}{number}",
            headers={"Accept-Version": "3"},
            timeout=15,
        )
        if response.status_code == 429:
            return {"error": "Lookup rate limit reached. Try again later."}
        if response.status_code != 200:
            return {"error": "BIN metadata is unavailable."}

        data = response.json()
        country = data.get("country") or {}
        bank = data.get("bank") or {}

        return {
            "bin": number,
            "scheme": data.get("scheme") or "UNKNOWN",
            "brand": data.get("brand") or "UNKNOWN",
            "type": data.get("type") or "UNKNOWN",
            "bank": bank.get("name") or "UNKNOWN",
            "country": country.get("name") or "UNKNOWN",
            "country_code": country.get("alpha2") or "",
        }
    except requests.RequestException:
        return {"error": "Network error while contacting the BIN metadata service."}
    except ValueError:
        return {"error": "The BIN metadata service returned invalid data."}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome! Use /bin followed by a 6- or 8-digit BIN/IIN.\n"
        "Example: /bin 429570"
    )


async def bin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /bin 429570")
        return

    status = await update.message.reply_text("🔎 Looking up public BIN metadata...")
    data = await asyncio.to_thread(bin_lookup, context.args[0])

    if "error" in data:
        await status.edit_text(f"❌ {data['error']}")
        return

    flag = country_flag(data["country_code"])
    message = (
        "━━━━ 💳 BIN INFORMATION ━━━━\n\n"
        f"🍀 BIN/IIN: {data['bin']}\n"
        f"🏷️ Scheme: {data['scheme']}\n"
        f"💳 Brand: {data['brand']}\n"
        f"📂 Type: {data['type']}\n"
        f"🏛️ Bank: {data['bank']}\n"
        f"🌍 Country: {data['country']} {flag}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "ℹ️ Public BIN metadata only. This does not verify a card or payment."
    )
    await status.edit_text(message)


def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError("Set the BOT_TOKEN environment variable before starting.")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bin", bin_command))
    app.run_polling()


if __name__ == "__main__":
    main()
