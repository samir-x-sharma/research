import numpy as np
import pandas as pd

SPECS = {
    "ZT": {"mult": 2000.0, "comm": 0.85},
    "ZF": {"mult": 1000.0, "comm": 0.85},
    "ZN": {"mult": 1000.0, "comm": 0.85},
    "ZB": {"mult": 1000.0, "comm": 0.85},
}

def generate_sample_data(n_days=750, seed=42):
    np.random.seed(seed)
    dates = pd.bdate_range(end="2026-12-17", periods=n_days)
    rate_shock = np.cumsum(np.random.normal(0, 0.04, n_days))
    slope_shock = np.zeros(n_days)
    for t in range(1, n_days):
        slope_shock[t] = 0.92 * slope_shock[t-1] + np.random.normal(0, 0.015)
    y5 = 4.10 + rate_shock - 0.5 * slope_shock
    y10 = 4.25 + rate_shock + 0.5 * slope_shock
    return pd.DataFrame({
        "date": dates,
        "px_front": 108.0 - (y5 - 4.10) * 4.25 * 1.08, "dur_front": 4.25, "cf_front": 0.9150,
        "px_back": 111.0 - (y10 - 4.25) * 6.45 * 1.11, "dur_back": 6.45, "cf_back": 0.8820,
    }).set_index("date")

def compute_curve_signals(df, leg_front="ZF", leg_back="ZN", lookback=60, z_entry=1.75):
    res = df.copy()
    mf, mb = SPECS[leg_front]["mult"], SPECS[leg_back]["mult"]
    res["dv01_front"] = (res["px_front"] * res["cf_front"] * res["dur_front"] * mf) / 10000.0
    res["dv01_back"] = (res["px_back"] * res["cf_back"] * res["dur_back"] * mb) / 10000.0
    res["exact_ratio"] = res["dv01_back"] / res["dv01_front"]
    base_back = 2 if (leg_front == "ZF" and leg_back == "ZN") else 1
    res["qty_back"] = base_back
    res["qty_front"] = np.round(res["exact_ratio"] * base_back).astype(int)
    res["spread_usd"] = (res["qty_front"] * res["px_front"] * mf) - (res["qty_back"] * res["px_back"] * mb)
    res["z_score"] = (res["spread_usd"] - res["spread_usd"].rolling(lookback).mean()) / res["spread_usd"].rolling(lookback).std()
    res["is_friday"] = res.index.dayofweek == 4
    raw = np.where(res["z_score"] <= -z_entry, 1, np.where(res["z_score"] >= z_entry, -1, 0))
    res["weekly_signal"] = np.where(res["is_friday"], raw, 0)
    return res
