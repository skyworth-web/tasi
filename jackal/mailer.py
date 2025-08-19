
from __future__ import annotations
import os, smtplib
from email.message import EmailMessage

def send_email(subject: str, body: str):
    user = os.getenv("MAIL_USER")
    pwd  = os.getenv("MAIL_PASS")  # Prefer App Passwords
    to   = os.getenv("MAIL_TO")
    host = os.getenv("MAIL_SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("MAIL_SMTP_PORT", "465"))
    if not all([user, pwd, to]):
        print("[Mailer] Missing MAIL_USER/MAIL_PASS/MAIL_TO env vars. Skipping email send.")
        return False
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = user, to, subject
    msg.set_content(body)
    with smtplib.SMTP_SSL(host, port) as s:
        s.login(user, pwd)
        s.send_message(msg)
    print("[Mailer] Email sent.")
    return True
