# Jackal Box Sniper Edition – Ultimate PRO (Pinned Defaults)
Run with capital exclusion and ROI filter baked-in.
```
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python jackal/run_jackal.py --capital 10000 --symbol 2280
```
Defaults (config): max_lock=0.10, min_rr=1.5, EntryIQ>=80, TZ=Asia/Riyadh.
Outputs under `artifacts/` and `signals_latest.csv`.
## Live Data from TradingView
You can run Jackal on live TradingView data (historical bars pulled on-demand):

```
export TV_USERNAME="your_tradingview_username"   # optional if not needed
export TV_PASSWORD="your_tradingview_password"   # optional if not needed
python jackal/run_jackal.py --live --exchange TADAWUL --symbol 2280 --interval 15m --bars 1500
```

- **exchange**: TradingView exchange code (e.g., `TADAWUL`)
- **interval**: bar timeframe (e.g., `15m`, `60m`, `1D`). Strategy internally uses 15m; other intervals are downsampled to 15m.
- **bars**: number of bars to pull.

Note: Requires `tvdatafeed` (already added to `requirements.txt`). If TradingView requires login for your symbols, set `TV_USERNAME` and `TV_PASSWORD` env vars.



## Best-Outputs Profile (Default)
- Capital Exclusion (max_lock): **0.08**
- Min Reward:Risk (min_rr): **1.8**
- Entry IQ min: **85**
- Active day threshold: tightened
- Exports: `signals_latest.csv` + `artifacts/top5_candidates.csv`


## Time Component (Auto)
Running `python jackal/run_jackal.py` will automatically:
- find latest signals CSV in `./outputs/`,
- add `expected_duration` + `valid_until` columns (Asia/Riyadh),
- print: `Trade Duration: 45–90 min` to console.
Manual:
`python -m jackal.augment_outputs_with_time outputs/signals.csv` -> creates `outputs/signals_with_time.csv`.


## Sending Signals (Email & WhatsApp)
After you run `python jackal/run_jackal.py`, the script will:
- enrich the latest CSV with `expected_duration` & `valid_until`,
- print `Trade Duration: ...`,
- **optionally** send the latest signal via Email/WhatsApp if env vars are set.

Enable sending by setting env vars before running:
```
# Email
export EMAIL_ENABLED=1
export MAIL_USER="your_email@example.com"
export MAIL_PASS="your_app_password"   # use App Passwords
export MAIL_TO="destination@example.com"
export MAIL_SMTP_HOST="smtp.gmail.com"
export MAIL_SMTP_PORT=465

# WhatsApp via Twilio
export WHATSAPP_ENABLED=1
export TWILIO_SID="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export TWILIO_TOKEN="xxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export WHATSAPP_FROM="whatsapp:+14155238886"     # Sandbox or approved number
export WHATSAPP_TO="whatsapp:+9665xxxxxxxx"
```
If vars are missing, the script will skip sending and just print the message.


## Forced Message Output
After each run, a compact English message is ALWAYS printed and saved to `outputs/latest_message.txt`,
independent of email/WhatsApp settings. The message includes the computed Trade Duration.
