import hashlib
import hmac
import json
import os
import re

import requests
from dotenv import load_dotenv
from flask import Flask, request

load_dotenv(override=True)
TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["WHATSAPP_PHONE_ID"]
VERIFY_TOKEN = os.environ["WHATSAPP_VERIFY_TOKEN"]
APP_SECRET = os.environ["WHATSAPP_APP_SECRET"]

with open("attivita.json", encoding="utf-8") as f:
    DATI = json.load(f)

SALUTI = {"ciao", "salve", "buongiorno", "buonasera", "start"}
app = Flask(__name__)


def cerca(testo):
    parole = set(re.findall(r"\w+", testo.lower()))
    punti = {k: len(parole & set(v["parole"])) for k, v in DATI["faq"].items()}
    migliore = max(punti, key=lambda k: (punti[k], k == "urgenze"))
    if punti[migliore]:
        return DATI["faq"][migliore]["testo"]
    return DATI["benvenuto"] if parole & SALUTI else DATI["non_capito"]


def invia(numero, testo):
    """Manda la risposta insieme al menu (lista di WhatsApp)."""
    righe = [{"id": k, "title": v["titolo"][:24]} for k, v in DATI["faq"].items()]
    corpo = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {"text": testo},
            "action": {"button": "Argomenti", "sections": [{"rows": righe}]},
        },
    }
    r = requests.post(
        f"https://graph.facebook.com/v23.0/{PHONE_ID}/messages",
        headers={"Authorization": f"Bearer {TOKEN}"}, json=corpo, timeout=15)
    if not r.ok:
        print("Errore invio:", r.status_code, r.text)


@app.get("/webhook")
def verifica():
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge", "")
    return "Token di verifica errato", 403


@app.post("/webhook")
def ricevi():
    firma = "sha256=" + hmac.new(APP_SECRET.encode(), request.get_data(),
                                 hashlib.sha256).hexdigest()
    ricevuta = request.headers.get("X-Hub-Signature-256", "")
    if not hmac.compare_digest(firma.encode(), ricevuta.encode()):
        return "Firma non valida", 403

    for entry in request.get_json().get("entry", []):
        for change in entry.get("changes", []):
            for msg in change.get("value", {}).get("messages", []):
                if msg["type"] == "text":
                    invia(msg["from"], cerca(msg["text"]["body"]))
                elif msg["type"] == "interactive" and "list_reply" in msg["interactive"]:
                    scelta = msg["interactive"]["list_reply"]["id"]
                    invia(msg["from"], DATI["faq"][scelta]["testo"])
    return "ok"


if __name__ == "__main__":
    app.run(port=8000)
