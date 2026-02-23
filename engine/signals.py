def funding_bias(rate, config):
    threshold = config["strategy"]["funding_threshold"]
    if rate > threshold:
        return -1
    elif rate < -threshold:
        return 1
    return 0


def generate_signal(row, imbalance, funding_signal, config):

    signal = 0
    
    # 1. Regime Detection
    adx_threshold = config["strategy"].get("adx_threshold", 25)
    is_trending = row["adx"] > adx_threshold
    
    # 2. Strategy Logic
    if is_trending:
        # Trend Following (Momentum)
        # Simple Example: Price > VWAP + Band -> Long
        atr_mult = config["strategy"]["vwap_atr_multiplier"]
        if row["close"] > row["vwap"] + row["atr"] * atr_mult:
            signal = 1
        elif row["close"] < row["vwap"] - row["atr"] * atr_mult:
            signal = -1
            
    else:
        # Mean Reversion (Ranging)
        # Long if Price < VWAP (oversold) AND RSI < 30
        # Short if Price > VWAP (overbought) AND RSI > 70
        if row["close"] < row["vwap"] and row["rsi"] < config["strategy"]["rsi_long"]:
            signal = 1
        elif row["close"] > row["vwap"] and row["rsi"] > config["strategy"]["rsi_short"]:
            signal = -1

    # 3. Filters
    if funding_signal != 0:
        # If funding is high against us, don't take the trade or flip it
        # Here we just override if funding signal is strong (optional)
        pass 

    if signal == 1 and imbalance < 0:
        signal = 0
    if signal == -1 and imbalance > 0:
        signal = 0

    return signal
