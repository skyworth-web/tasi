from __future__ import annotations
import os
import pandas as pd

try:
	import plotly.graph_objects as go
except Exception:
	go = None


def plot_symbol_snapshot(df: pd.DataFrame, symbol: str, out_dir: str) -> str:
	if go is None:
		raise ImportError("plotly is not installed. Please install 'plotly' to enable charting.")
	os.makedirs(out_dir, exist_ok=True)
	data = df.copy()
	data = data.sort_values('timestamp')
	# Base price trace
	fig = go.Figure()
	fig.add_trace(go.Scatter(x=data['timestamp'], y=data['close'], mode='lines', name='Close'))
	# BUY/SELL markers
	if 'buy_cond' in data.columns:
		buys = data[data['buy_cond'] == True]
		if not buys.empty:
			fig.add_trace(go.Scatter(x=buys['timestamp'], y=buys['close'], mode='markers', name='BUY', marker=dict(color='green', size=8, symbol='triangle-up')))
	if 'sell_cond' in data.columns:
		sells = data[data['sell_cond'] == True]
		if not sells.empty:
			fig.add_trace(go.Scatter(x=sells['timestamp'], y=sells['close'], mode='markers', name='SELL', marker=dict(color='red', size=8, symbol='triangle-down')))
	# TP/SL lines from latest row with both values
	latest = data.dropna(subset=['tp','sl']) if 'tp' in data.columns and 'sl' in data.columns else pd.DataFrame()
	if not latest.empty:
		row = latest.iloc[-1]
		tp = float(row['tp']); sl = float(row['sl'])
		t0 = data['timestamp'].min(); t1 = data['timestamp'].max()
		fig.add_hline(y=tp, line_color='blue', line_dash='dash', annotation_text='TP', annotation_position='top left')
		fig.add_hline(y=sl, line_color='orange', line_dash='dash', annotation_text='SL', annotation_position='bottom left')
	fig.update_layout(title=f"{symbol} Signals", xaxis_title="Time", yaxis_title="Price", template='plotly_white', legend=dict(orientation='h'))
	out_path = os.path.join(out_dir, f"{symbol}_signals.html")
	fig.write_html(out_path)
	return out_path
