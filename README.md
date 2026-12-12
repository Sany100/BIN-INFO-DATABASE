# BIN-INFO-DATABASE

A Telegram bot for looking up public BIN/IIN metadata (scheme, brand, card type, issuing bank, and country).

## Repository layout

- `bot/main.py` — Telegram bot and public metadata lookup
- `database/bins.json` — optional local metadata cache
- `requirements.txt` — Python dependencies

## Run in Google Colab

Install dependencies:

```python
!pip install -r https://raw.githubusercontent.com/Sany100/BIN-INFO-DATABASE/main/requirements.txt
```

Set the Telegram bot token without committing it to GitHub:

```python
import os
from getpass import getpass

os.environ["BOT_TOKEN"] = 9178129843:AAFxaCxm13Y70rDMQamupTnDHEegxPS7lUc("Telegram bot token: 9178129843:AAFxaCxm13Y70rDMQamupTnDHEegxPS7lUc")
```

Download and run the bot:

```python
!wget -q https://raw.githubusercontent.com/Sany100/BIN-INFO-DATABASE/main/bot/main.py -O main.py
!python main.py
```

## Commands

- `/start` — show help
- `/bin 429570` — look up a 6- or 8-digit BIN/IIN

## Notes

- Uses the public BIN metadata endpoint at binlist.net; availability and rate limits are controlled by that service.
- Results are informational and may be incomplete or outdated.
- This project does not verify payment cards, CVV values, 3-D Secure/VBV status, or merchant acceptance.
- Never send or store full payment card numbers, CVVs, PINs, or other payment credentials.
- Keep `BOT_TOKEN` in Colab secrets or an environment variable. Never commit it to this repository.
