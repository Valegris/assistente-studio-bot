import json
import os
import re

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (Application, CallbackQueryHandler, CommandHandler,
                          ContextTypes, MessageHandler, filters)

load_dotenv(override=True)

with open("attivita.json", encoding="utf-8") as f:
    DATI = json.load(f)

SALUTI = {"ciao", "salve", "buongiorno", "buonasera", "start"}


def menu():
    bottoni = [InlineKeyboardButton(v["titolo"], callback_data=k)
               for k, v in DATI["faq"].items()]
    return InlineKeyboardMarkup([bottoni[i:i + 2] for i in range(0, len(bottoni), 2)])


def cerca(testo):
    """Restituisce la FAQ con più parole in comune col messaggio."""
    parole = set(re.findall(r"\w+", testo.lower()))
    punti = {k: len(parole & set(v["parole"])) for k, v in DATI["faq"].items()}
    # a parità vince l'urgenza
    migliore = max(punti, key=lambda k: (punti[k], k == "urgenze"))
    return DATI["faq"][migliore]["testo"] if punti[migliore] else None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(DATI["benvenuto"], reply_markup=menu())


async def bottone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(DATI["faq"][query.data]["testo"], reply_markup=menu())


async def messaggio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    testo = update.message.text
    risposta = cerca(testo)
    if not risposta:
        parole = set(re.findall(r"\w+", testo.lower()))
        risposta = DATI["benvenuto"] if parole & SALUTI else DATI["non_capito"]
    await update.message.reply_text(risposta, reply_markup=menu())


app = Application.builder().token(os.getenv("TELEGRAM_TOKEN")).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(bottone))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, messaggio))
app.run_polling()
