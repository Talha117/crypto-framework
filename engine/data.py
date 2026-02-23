import pandas as pd

def fetch_ohlcv(exchange, symbol, timeframe, limit=1000):
    bars = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    df = pd.DataFrame(bars, columns=[
        "timestamp","open","high","low","close","volume"
    ])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df
