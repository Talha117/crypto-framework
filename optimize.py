import optuna
import yaml
from engine.exchange import create_exchange
from engine.data import fetch_ohlcv
from engine.indicators import add_indicators
from engine.signals import generate_signal
from engine.backtester import backtest, performance

def load_config():
    with open("config.yaml") as f:
        return yaml.safe_load(f)

# Global data to avoid fetching every trial
CONFIG = load_config()
EXCHANGE = create_exchange(CONFIG)
DF_RAW = fetch_ohlcv(EXCHANGE, CONFIG["trading"]["symbol"], CONFIG["trading"]["timeframe"], limit=2000)

def objective(trial):
    # Suggest parameters
    rsi_window = trial.suggest_int("rsi_window", 
                                   CONFIG["optimization"]["params"]["rsi_window"][0], 
                                   CONFIG["optimization"]["params"]["rsi_window"][1])
    atr_window = trial.suggest_int("atr_window", 
                                   CONFIG["optimization"]["params"]["atr_window"][0], 
                                   CONFIG["optimization"]["params"]["atr_window"][1])
    rsi_long = trial.suggest_int("rsi_long", 
                                 CONFIG["optimization"]["params"]["rsi_long"][0], 
                                 CONFIG["optimization"]["params"]["rsi_long"][1])
    rsi_short = trial.suggest_int("rsi_short", 
                                  CONFIG["optimization"]["params"]["rsi_short"][0], 
                                  CONFIG["optimization"]["params"]["rsi_short"][1])
    
    # Update config for this trial
    trial_config = CONFIG.copy()
    trial_config["strategy"]["rsi_window"] = rsi_window
    trial_config["strategy"]["atr_window"] = atr_window
    trial_config["strategy"]["rsi_long"] = rsi_long
    trial_config["strategy"]["rsi_short"] = rsi_short
    
    # Run Strategy
    df = DF_RAW.copy()
    df = add_indicators(df, trial_config)
    df = df.dropna().reset_index(drop=True)
    df["signal"] = 0
    
    for i in range(len(df)):
        df.loc[i, "signal"] = generate_signal(
            df.iloc[i],
            imbalance=0,
            funding_signal=0,
            config=trial_config
        )
        
    # Backtest
    capital, trades = backtest(df, trial_config)
    perf = performance(trades)
    
    return perf.get("avg_return", -1.0)

def main():
    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=CONFIG["optimization"]["n_trials"])
    
    print("Best params:", study.best_params)
    print("Best return:", study.best_value)

if __name__ == "__main__":
    main()
