from .backtester import backtest

def walk_forward(df, config, train_ratio=0.6):

    split = int(len(df) * train_ratio)

    train = df[:split]
    test = df[split:]

    best_capital = -999
    best_mult = 0.3

    for mult in [0.2, 0.3, 0.4, 0.5]:
        config["strategy"]["vwap_atr_multiplier"] = mult
        cap, _ = backtest(train, config)
        if cap > best_capital:
            best_capital = cap
            best_mult = mult

    config["strategy"]["vwap_atr_multiplier"] = best_mult

    return backtest(test, config)
