import pandas as pd
from curve_signals import SPECS, generate_sample_data, compute_curve_signals

def backtest_weekly_spread(df, leg_front="ZF", leg_back="ZN", stop_usd=1250.0, max_hold_days=15):
    mf, mb = SPECS[leg_front]["mult"], SPECS[leg_back]["mult"]
    cf, cb = SPECS[leg_front]["comm"], SPECS[leg_back]["comm"]
    trades, pos, pending, entry_date, entry_sp, qf, qb, hold = [], 0, 0, None, 0.0, 0, 0, 0
    for dt, row in df.iterrows():
        if pos == 0 and pending != 0:
            pos, pending, entry_date = pending, 0, dt
            qf, qb = int(row["qty_front"]), int(row["qty_back"])
            entry_sp = (qf * row["px_front"] * mf) - (qb * row["px_back"] * mb)
            hold = 0
            continue
        if pos != 0:
            hold += 1
            curr_sp = (qf * row["px_front"] * mf) - (qb * row["px_back"] * mb)
            net = pos * (curr_sp - entry_sp) - 2 * (qf * cf + qb * cb)
            if (pos == 1 and row["z_score"] >= 0) or (pos == -1 and row["z_score"] <= 0) or net <= -stop_usd or hold >= max_hold_days:
                trades.append({"entry": entry_date, "exit": dt, "dir": "Steepener" if pos == 1 else "Flattener", "days": hold, "net_pnl": round(net, 2)})
                pos = 0
        if pos == 0 and row["weekly_signal"] != 0:
            pending = int(row["weekly_signal"])
    return pd.DataFrame(trades)

if __name__ == "__main__":
    sig = compute_curve_signals(generate_sample_data())
    log = backtest_weekly_spread(sig)
    print(log.tail())
