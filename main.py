import yaml
import logging
import os
from datetime import datetime
from engine.exchange import create_exchange
from engine.data import fetch_ohlcv
from engine.indicators import add_indicators
from engine.signals import generate_signal
from engine.backtester import backtest, performance

def setup_logging():
    os.makedirs("logs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"logs/run_{timestamp}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("main")

def load_config():
    with open("config.yaml") as f:
        return yaml.safe_load(f)

import argparse
import time
from engine.executor import Executor

def main():
    parser = argparse.ArgumentParser(description="Crypto Futures Bot")
    parser.add_argument("--mode", choices=["backtest", "live"], default="backtest", help="Execution mode")
    args = parser.parse_args()

    logger = setup_logging()
    logger.info(f"Starting Crypto Futures Bot in {args.mode.upper()} mode")

    try:
        config = load_config()
        logger.info("Configuration loaded successfully")
        
        exchange = create_exchange(config)
        logger.info(f"Exchange initialized: {config['exchange']['name']} (Testnet: {config['exchange']['testnet']})")

        if args.mode == "backtest":
            logger.info(f"Fetching data for {config['trading']['symbol']} timeframe {config['trading']['timeframe']}...")
            df = fetch_ohlcv(
                exchange,
                config["trading"]["symbol"],
                config["trading"]["timeframe"]
            )
            logger.info(f"Fetched {len(df)} candles")

            logger.info("Calculating indicators...")
            df = add_indicators(df, config)
            logger.info("Indicators added")

            df["signal"] = 0
            logger.info("Generating signals...")

            for i in range(len(df)):
                df.loc[i, "signal"] = generate_signal(
                    df.iloc[i],
                    imbalance=0,
                    funding_signal=0,
                    config=config
                )
            
            signal_counts = df["signal"].value_counts()
            logger.info(f"Signals generated: {signal_counts.to_dict()}")

            logger.info("Running backtest...")
            capital, trades = backtest(df, config)

            logger.info(f"Final Capital: {capital}")
            perf = performance(trades)
            logger.info(f"Performance: {perf}")

        elif args.mode == "live":
            if not config["execution"]["live_trading"]:
                 logger.warning("Live trading is disabled in config.yaml! Set execution.live_trading to true.")
                 return

            executor = Executor(exchange, config)
            logger.info("Live trading loop started...")
            
            while True:
                try:
                    # 1. Fetch latest data
                    df = fetch_ohlcv(exchange, config["trading"]["symbol"], config["trading"]["timeframe"], limit=100)
                    df = add_indicators(df, config)
                    
                    # 2. Generate signal for the last closed candle
                    last_row = df.iloc[-1]
                    signal = generate_signal(last_row, imbalance=0, funding_signal=0, config=config)
                    
                    logger.info(f"Price: {last_row['close']}, Signal: {signal}")
                    
                    # 3. Execute
                    # Pass current price and ATR for dynamic sizing and TP/SL
                    current_price = last_row['close']
                    current_atr = last_row['atr']
                    
                    if signal != 0:
                        executor.execute_order(signal, current_price, current_atr)
                    else:
                        # Also check TP/SL even if no signal change (maintain position)
                        executor.execute_order(0, current_price, current_atr)
                    
                    # Sleep for timeframe (simplified, e.g. 60s)
                    # In real production this should sync with candle close
                    time.sleep(60) 
                    
                except Exception as e:
                    logger.error(f"Error in live loop: {e}")
                    time.sleep(10)

    except Exception as e:
        logger.exception("An error occurred during execution")
        raise

if __name__ == "__main__":
    main()
