# Assistente automatico per studi professionali (Telegram e WhatsApp)

Bot dimostrativo per studi di commercialisti e avvocati: risponde alle domande frequenti
con un menu di argomenti e riconosce le parole chiave nei messaggi liberi.
Tutti i dati dello studio sono inventati.

## Funzioni
- FAQ su orari, sede, servizi, appuntamenti, documenti, partita IVA, compensi e urgenze
- Testi modificabili in `attivita.json`, senza toccare il codice
- WhatsApp Cloud API con verifica della firma del webhook

## Installazione
```
python -m venv .venv
.venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copiare `.env.example` in `.env` e inserire le proprie chiavi.

## Avvio
- Telegram: `python bot.py`
- WhatsApp: `python whatsapp_bot.py`, poi `ngrok http 8000` e configurare su Meta
  il webhook `https://<indirizzo>/webhook` (campo `messages`)

## Prossimi sviluppi
Richiesta di appuntamenti, passaggio a un operatore, AI per le domande libere.
