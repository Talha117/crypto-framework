import ta
import numpy as np

def add_indicators(df, config):

    df["atr"] = ta.volatility.AverageTrueRange(
        df["high"], df["low"], df["close"],
        window=config["strategy"]["atr_window"]
    ).average_true_range()

    df["rsi"] = ta.momentum.RSIIndicator(
        df["close"],
        window=config["strategy"]["rsi_window"]
    ).rsi()

    df["vwap"] = (df["close"] * df["volume"]).cumsum() / df["volume"].cumsum()

    df["vol_regime"] = df["atr"] / df["close"]
    
    # Advanced Indicators
    
    # 1. ADX (Trend Strength)
    df["adx"] = ta.trend.ADXIndicator(df["high"], df["low"], df["close"], window=14).adx()
    
    # 2. Log Returns (Stationarity)
    df["log_ret"] = np.log(df["close"] / df["close"].shift(1))
    
    # 3. Rolling Z-Score (Mean Reversion)
    # (Price - Rolling Mean) / Rolling Std
    rolling_window = 20
    rolling_mean = df["close"].rolling(window=rolling_window).mean()
    rolling_std = df["close"].rolling(window=rolling_window).std()
    df["z_score"] = (df["close"] - rolling_mean) / rolling_std

    return df
