def backtest_signals(df):
    wins=losses=trades=0; equity=0.0; state=None
    for i in range(1,len(df)):
        row=df.iloc[i]
        if state is None:
            if row.get('buy_cond',False): state={'side':'long','entry':row['close'],'tp':row['tp'],'sl':row['sl']}; trades+=1
            elif row.get('sell_cond',False): state={'side':'short','entry':row['close'],'tp':row['tp'],'sl':row['sl']}; trades+=1
        else:
            if state['side']=='long':
                if row['low']<=state['sl']: losses+=1; equity+=(state['sl']-state['entry']); state=None
                elif row['high']>=state['tp']: wins+=1; equity+=(state['tp']-state['entry']); state=None
            else:
                if row['high']>=state['sl']: losses+=1; equity+=(state['entry']-state['sl']); state=None
                elif row['low']<=state['tp']: wins+=1; equity+=(state['entry']-state['tp']); state=None
    winrate=wins/max(1,trades); return {'trades':trades,'wins':wins,'losses':losses,'winrate':winrate,'pnl_points':equity}
