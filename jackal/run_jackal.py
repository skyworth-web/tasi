import argparse, os, time, pandas as pd
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("[Config] .env file loaded successfully")
    tv_user = os.getenv("TV_USERNAME")
    if tv_user:
        print(f"[Config] TradingView username: {tv_user}")
    else:
        print("[Config] No TV_USERNAME found in .env")
except Exception:
    print("[Config] Failed to load .env file")
from jackal.config import load_config
from jackal.indicators.squeeze_pro import squeeze_pro
from jackal.indicators.sma import sma
from jackal.indicators.rsi import rsi
from jackal.strategy.entry_rules import entry_signals
from jackal.strategy.entry_iq import entry_iq
from jackal.strategy.tp_sl import dynamic_tp_sl
from jackal.filters.volume_active import volume_is_active
from jackal.filters.active_day import is_active_day
from jackal.filters.institutional import institutional_flow
from jackal.filters.heavy_exclusion import exclude_heavy
from jackal.filters.rm_roi import rm_roi_accept
from jackal.backtest.engine import backtest_signals
from jackal.reports.exclusion_report import write_exclusion_report
from jackal.reports.nightly_pick import write_nightly_pick
from jackal.reports.cold_day import write_cold_day_note

try:
    from jackal.data.tradingview_provider import fetch_tradingview_ohlcv
except Exception as _:
    fetch_tradingview_ohlcv = None
try:
    from jackal.data.yahoo_provider import fetch_yahoo_ohlcv
except Exception as _:
    fetch_yahoo_ohlcv = None

def resample_60m(df15: pd.DataFrame) -> pd.DataFrame:
    df=df15.copy().set_index('timestamp')
    o=df['open'].resample('60min').first(); h=df['high'].resample('60min').max(); l=df['low'].resample('60min').min(); c=df['close'].resample('60min').last(); v=df['volume'].resample('60min').sum()
    out=pd.concat([o,h,l,c,v],axis=1); out.columns=['open','high','low','close','volume']; return out.dropna()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--capital', type=float, default=10000.0)
    parser.add_argument('--symbol', type=str, default='2280')
    parser.add_argument('--csv', type=str, default='tests/data_fixtures/sample_tasi.csv')
    parser.add_argument('--live', action='store_true', help='Fetch live data from TradingView instead of CSV')
    parser.add_argument('--exchange', type=str, default='TADAWUL', help='TradingView exchange code (e.g., TADAWUL)')
    parser.add_argument('--interval', type=str, default='15m', help='Bar interval for live data (default: 15m)')
    parser.add_argument('--bars', type=int, default=1000, help='Number of bars to fetch for live mode')
    parser.add_argument('--provider', type=str, default='tv', choices=['tv','yahoo'], help='Live data provider: tv or yahoo')
    parser.add_argument('--scan', action='store_true', help='Scan market using symbols file (TASI)')
    parser.add_argument('--symbols-file', type=str, default=None, help='CSV file with TASI symbols (column: symbol)')
    parser.add_argument('--watch', type=int, default=0, help='If >0, continuously rescan every N seconds (scan mode)')
    args=parser.parse_args()

    cfg=load_config()
    max_lock=cfg.max_locked_cap_ratio; min_rr=cfg.min_rr

    if args.scan:
        from .utils.symbols import load_tasi_symbols
        from .market_scanner import scan_market
        syms = load_tasi_symbols(args.symbols_file)
        os.makedirs('artifacts', exist_ok=True)
        sent_cache=set()
        def _notify(dfrow: dict):
            # Build message
            msg = (
                f"Jackal Signal | Symbol: {dfrow['symbol']} | Entry: {dfrow['close']} | "
                f"TP: {dfrow['tp']} | SL: {dfrow['sl']} | IQ: {dfrow.get('entry_iq','')} | RR: {round(dfrow.get('rr',0.0),2)}"
            )
            print("[Notify]", msg)
            # Email
            if os.getenv("EMAIL_ENABLED", "0") == "1":
                try:
                    from .mailer import send_email
                    send_email(subject=f"Jackal Signal {dfrow['symbol']}", body=msg)
                except Exception as e:
                    print(f"[Notify][Email] Failed: {e}")
            # WhatsApp
            if os.getenv("WHATSAPP_ENABLED", "0") == "1":
                try:
                    from .whatsapp_sender import send_whatsapp
                    send_whatsapp(body=msg)
                except Exception as e:
                    print(f"[Notify][WhatsApp] Failed: {e}")

        def _run_scan_once():
            dfscan = scan_market(syms, exchange=args.exchange, provider=args.provider)
            outp = os.path.join('artifacts','scan_results.csv')
            dfscan.to_csv(outp, index=False, encoding='utf-8-sig')
            print(f"Scan complete. Saved {len(dfscan)} rows to {outp}")
            # Sort best
            if not dfscan.empty and 'rr' in dfscan.columns and 'entry_iq' in dfscan.columns:
                ranked = dfscan.sort_values(['entry_iq','rr'], ascending=[False, False])
                best = ranked.iloc[0]
                key = (best['symbol'], str(best['timestamp']))
                if key not in sent_cache and float(best.get('entry_iq',0)) >= 85.0:
                    sent_cache.add(key)
                    _notify(dict(best))
            else:
                print("No valid candidates this scan.")

        if args.watch > 0:
            while True:
                try:
                    _run_scan_once()
                except Exception as e:
                    print(f"[Scan] Error: {e}")
                time.sleep(args.watch)
        else:
            _run_scan_once()
        return
    
    if args.live:
        if args.provider == 'tv':
            if fetch_tradingview_ohlcv is None:
                raise SystemExit('Live mode (tv) needs tvDatafeed. Install via requirements.txt')
            df=fetch_tradingview_ohlcv(symbol=args.symbol, exchange=args.exchange, interval=args.interval, n_bars=args.bars)
        else:
            if fetch_yahoo_ohlcv is None:
                raise SystemExit('Live mode (yahoo) needs yfinance. Install via: pip install yfinance')
            df=fetch_yahoo_ohlcv(symbol=args.symbol, exchange=args.exchange, interval=args.interval, n_bars=args.bars)
        # Ensure 15m base timeframe for strategy
        if args.interval != '15m':
            dfi=df.copy().set_index('timestamp')
            o=dfi['open'].resample('15min').first(); h=dfi['high'].resample('15min').max(); l=dfi['low'].resample('15min').min(); c=dfi['close'].resample('15min').last(); v=dfi['volume'].resample('15min').sum(); s=dfi['symbol'].resample('15min').last().fillna(args.symbol)
            df=pd.concat([s.rename('symbol'), o, h, l, c, v],axis=1).reset_index().dropna()
    else:
        df=pd.read_csv(args.csv, parse_dates=['timestamp'])
        df=df[df['symbol']==args.symbol].reset_index(drop=True)
        if df.empty: raise SystemExit(f'No data for symbol {args.symbol} in {args.csv}')

    df=squeeze_pro(df)
    df['rsi']=rsi(df['close']).clip(0,100)
    df['sma20']=sma(df['close'],20); df['sma50']=sma(df['close'],50)
    df['active_vol']=volume_is_active(df); df['active_day']=is_active_day(df); df['inst_flow']=institutional_flow(df)

    df60=resample_60m(df)
    signals=entry_signals(df.set_index('timestamp'), df60, cfg.rsi_buy_threshold, cfg.rsi_sell_threshold)
    # Avoid duplicate SMA columns on join
    signals=signals.drop(columns=['sma20','sma50'], errors='ignore')
    df=df.set_index('timestamp').join(signals).reset_index()

    dftpsl=dynamic_tp_sl(df.copy()); df['tp']=dftpsl['tp']; df['sl']=dftpsl['sl']
    df['entry_iq']=entry_iq(df)

    exclude_rows=[]; candidates=[]
    if exclude_heavy(args.symbol, cfg.heavy_symbols):
        exclude_rows.append({'symbol':args.symbol,'reason':'heavy_symbol_excluded'})
    else:
        for _, row in df.iterrows():
            if not (row.get('buy_cond',False) and row['active_vol'] and row['active_day'] and row['inst_flow']):
                continue
            if not rm_roi_accept(row, capital=args.capital, max_locked_cap_ratio=max_lock, min_expected_rr=min_rr):
                exclude_rows.append({'symbol':args.symbol,'reason':'capital_or_rr_reject'}); continue
            if row['entry_iq'] < cfg.entry_iq_min:
                exclude_rows.append({'symbol':args.symbol,'reason':'entry_iq_below_min'}); continue
            candidates.append(row)

    os.makedirs('artifacts/exclusion', exist_ok=True); os.makedirs('artifacts/nightly', exist_ok=True); os.makedirs('artifacts/logs', exist_ok=True)
    if exclude_rows: write_exclusion_report(exclude_rows,'artifacts/exclusion')

    if not candidates:
        write_cold_day_note('artifacts'); print('No qualified signals. Cold day / filtered out.')
    else:

        # Rank and export top candidates for transparency
        def _compute_rr(row):
            risk = abs(row['close'] - row['sl'])
            reward = abs(row['tp'] - row['close'])
            return (reward / risk) if risk > 0 else 0.0

    if candidates:
        cand_df = pd.DataFrame(candidates).copy()
        cand_df['rr'] = cand_df.apply(_compute_rr, axis=1)
        cand_df['locked_ratio'] = cand_df['close'] / float(args.capital)
        # Primary sort: Entry IQ desc, then rr desc, then volume desc
        cand_df = cand_df.sort_values(['entry_iq', 'rr', 'volume'], ascending=[False, False, False])
        cand_df.to_csv('artifacts/top5_candidates.csv', index=False, encoding='utf-8-sig')

        best = cand_df.iloc[0]
        pick = {
            'symbol': args.symbol,
            'timestamp': best['timestamp'],
            'entry': float(best['close']),
            'tp': float(best['tp']),
            'sl': float(best['sl']),
            'entry_iq': float(best['entry_iq']),
            'rr': float(best['rr']),
            'locked_ratio': float(best['locked_ratio'])
        }
        write_nightly_pick(pick, 'artifacts/nightly')
        pd.DataFrame([pick]).to_csv('signals_latest.csv', index=False, encoding='utf-8-sig')
        print('Signal:', pick)
        # Chart
        try:
            from .visuals.plot_signals import plot_symbol_snapshot
            chart_dir = os.path.join('artifacts','charts')
            plot_symbol_snapshot(df, args.symbol, chart_dir)
            print(f"Chart saved to {chart_dir}")
        except Exception as e:
            print(f"[Chart] Skipped: {e}")

    dfbt=df.dropna(subset=['tp','sl']).copy(); res=backtest_signals(dfbt); print('Backtest:', res)

if __name__=='__main__':
    main()

# === Auto Time Augment (EN) ===
def _jackal_auto_time_hook_print_duration():
    try:
        import os, glob, time
        from .augment_outputs_with_time import augment
        outputs_dir = os.path.join(os.getcwd(), "outputs")
        candidates = []
        if os.path.isdir(outputs_dir):
            candidates = glob.glob(os.path.join(outputs_dir, "*.csv"))
        if not candidates:
            print("[Jackal] No CSV outputs found in ./outputs to augment.")
            return
        now = time.time()
        recent = sorted([p for p in candidates if now - os.path.getmtime(p) < 2*3600],
                        key=os.path.getmtime, reverse=True)
        target = recent[0] if recent else max(candidates, key=os.path.getmtime)
        out_csv = augment(target)
        try:
            import pandas as pd
            df = pd.read_csv(out_csv)
            if "expected_duration" in df.columns and df["expected_duration"].notna().any():
                label = str(df.loc[df["expected_duration"].first_valid_index(), "expected_duration"])
                print(f"Trade Duration: {label}")
            else:
                print("Trade Duration: 60–120 min")
        except Exception as _:
            print("Trade Duration: 60–120 min")
    except Exception as e:
        print(f"[Jackal] Auto time hook failed: {e}")

if __name__ == "__main__":
    try:
        _jackal_auto_time_hook_print_duration()
    except Exception as _e:
        print(f"[Jackal] Hook error: {_e}")


# === Jackal Send Hook (Email/WhatsApp) ===
def _jackal_send_latest_signal():
    try:
        import os
        from .message_formatter import find_latest_csv, build_message_from_csv
        latest = find_latest_csv("outputs")
        if not latest:
            print("[Send] No outputs CSV found to send.")
            return
        msg = build_message_from_csv(latest)
        print(f"[Send] Message: {msg}")
        # Email (env-gated)
        if os.getenv("EMAIL_ENABLED", "0") == "1":
            from .mailer import send_email
            send_email(subject="Jackal Signal", body=msg)
        # WhatsApp (env-gated)
        if os.getenv("WHATSAPP_ENABLED", "0") == "1":
            from .whatsapp_sender import send_whatsapp
            send_whatsapp(body=msg)
    except Exception as e:
        print(f"[Send] Hook failed: {e}")

if __name__ == "__main__":
    try:
        _jackal_send_latest_signal()
    except Exception as _e:
        print(f"[Send] Error: {_e}")


# === Jackal FORCE MESSAGE (always print & save) ===
def _jackal_force_message_output():
    try:
        import os
        from .message_formatter import find_latest_csv, build_message_from_csv
        latest = find_latest_csv("outputs")
        if not latest:
            msg = "Jackal Signal | No outputs found | Trade Duration: 60–120 min"
            print(msg)
            # ensure outputs dir exists
            os.makedirs("outputs", exist_ok=True)
            with open(os.path.join("outputs","latest_message.txt"), "w", encoding="utf-8") as f:
                f.write(msg + "\n")
            return
        msg = build_message_from_csv(latest)
        print(msg)
        # Save to text for any external sender to pick up
        with open(os.path.join("outputs","latest_message.txt"), "w", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception as e:
        print(f"[ForceMessage] Failed: {e}")

# Ensure forced message runs even if other hooks fail
if __name__ == "__main__":
    try:
        _jackal_force_message_output()
    except Exception as _e:
        print(f"[ForceMessage] Error: {_e}")
