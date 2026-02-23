import numpy as np
import logging

logger = logging.getLogger(__name__)

def backtest(df, config):

    capital = config["backtest"]["initial_capital"]
    fee = config["execution"]["fee"]
    slippage = config["execution"]["slippage"]

    position = 0
    entry_price = 0
    trades = []

    for i in range(50, len(df)):

        row = df.iloc[i]
        signal = row["signal"]

        if position == 0 and signal != 0:
            position = signal
            entry_price = row["close"] * (1 + slippage * signal)
            logger.info(f"Entry: {'LONG' if signal == 1 else 'SHORT'} at {entry_price:.2f} (Time: {row['timestamp']})")

        elif position != 0:

            pnl = (row["close"] - entry_price) / entry_price * position
            
            # Check for Take Profit
            if pnl >= config["strategy"]["take_profit"]:
                pnl = config["strategy"]["take_profit"] - fee
                capital *= (1 + pnl)
                trades.append(pnl)
                logger.info(f"Exit (TP): {'LONG' if position == 1 else 'SHORT'} at {row['close']:.2f} (PnL: {pnl:.4f}, Capital: {capital:.2f})")
                position = 0
            
            # Check for Stop Loss
            elif pnl <= -config["strategy"]["stop_loss"]:
                pnl = -config["strategy"]["stop_loss"] - fee
                capital *= (1 + pnl)
                trades.append(pnl)
                logger.info(f"Exit (SL): {'LONG' if position == 1 else 'SHORT'} at {row['close']:.2f} (PnL: {pnl:.4f}, Capital: {capital:.2f})")
                position = 0

    return capital, trades


def performance(trades):
    if len(trades) == 0:
        return {}

    winrate = len([t for t in trades if t > 0]) / len(trades)
    avg = np.mean(trades)

    return {
        "total_trades": len(trades),
        "winrate": winrate,
        "avg_return": avg
    }
