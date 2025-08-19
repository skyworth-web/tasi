
from __future__ import annotations
import os

def send_whatsapp(body: str):
    sid = os.getenv("TWILIO_SID")
    token = os.getenv("TWILIO_TOKEN")
    wfrom = os.getenv("WHATSAPP_FROM")  # e.g., 'whatsapp:+14155238886' (Sandbox) or your approved number
    wto   = os.getenv("WHATSAPP_TO")    # e.g., 'whatsapp:+9665XXXXXXXX'
    if not all([sid, token, wfrom, wto]):
        print("[WhatsApp] Missing TWILIO_SID/TOKEN/WHATSAPP_FROM/WHATSAPP_TO. Skipping WhatsApp send.")
        return False
    try:
        from twilio.rest import Client
    except Exception as e:
        print("[WhatsApp] Twilio library not installed. Add 'twilio' to requirements if needed.")
        return False
    client = Client(sid, token)
    client.messages.create(from_=wfrom, to=wto, body=body)
    print("[WhatsApp] Message sent.")
    return True
