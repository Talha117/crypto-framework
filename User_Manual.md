# Crypto Futures Trading Framework
**User Manual & Documentation**

## 1. Overview
This is a modular quantitative trading framework for crypto futures (specifically designed for Binance Futures). It supports:
- **Backtesting** with historical data.
- **Reinforcement Learning (RL)** training using PPO/DQN.
- **Hyperparameter Optimization** using Optuna.
- **Live Trading** execution via CCXT.

## 2. Installation
### Prerequisites
- Python 3.8+
- Binance Futures Testnet Account (for safe testing)

### Setup
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure your API keys in `config.yaml` (see Section 3).

## 3. Configuration (`config.yaml`)
The `config.yaml` file controls all aspects of the bot.

### Exchange Section
```yaml
exchange:
  name: binance
  api_key: "YOUR_API_KEY"
  secret: "YOUR_SECRET_KEY"
  testnet: true  # <--- CRITICAL: Set to TRUE for Demo/Sandbox. Set to FALSE for Real Money.
```

> [!WARNING]
> **Real Money Risk**: If you set `testnet: false` AND `execution: live_trading: true`, the bot **WILL** trade with real funds on your main Binance account. Always double-check this setting!

### Strategy Section
Controls the logic for signal generation (RSI, ATR, ADX, VWAP).
```yaml
strategy:
  rsi_window: 14       # RSI period
  adx_threshold: 25    # Trend strength threshold
  stop_loss: 0.02      # 2% Stop Loss
  take_profit: 0.05    # 5% Take Profit
```

### Risk Management
```yaml
risk:
  use_kelly: true         # Use Kelly Criterion for sizing
  max_risk_per_trade: 0.05 # Cap risk at 5% of capital
```

## 4. Usage Modes

### A. Backtesting
Simulate the strategy on historical data.
```bash
python main.py --mode backtest
```
**Output:** Prints Final Capital, Win Rate, Average Return, and logs trades to `logs/`.

### B. Live Trading
Execute real orders on the exchange.
**Pre-requisite:** Set `execution: live_trading: true` in `config.yaml`.
```bash
python main.py --mode live
```
**Behavior:** 
- Loops indefinitely.
- Fetches data every cycle (default 60s).
- Generates signals and executes orders.

### C. Hyperparameter Optimization
Find the best parameters (e.g., RSI window) for the current market.
```bash
python optimize.py
```
**Output:** Prints the best parameter combination found by Optuna.

### D. Reinforcement Learning Training
Train an AI agent to trade.
```bash
python train.py
```
**Output:** Saves a trained model to `models/` folder.

## 5. Project Structure
- `main.py`: Entry point for Backtest and Live modes.
- `train.py`: Entry point for RL training.
- `optimize.py`: Entry point for Hyperparameter Optimization.
- `config.yaml`: Central configuration.
- `engine/`: Core logic modules.
  - `executor.py`: Handles order execution.
  - `backtester.py`: Simulates trades.
  - `risk.py`: Position sizing (Kelly Criterion).
  - `signals.py`: Signal logic (Trend/Mean Reversion).
  - `indicators.py`: Technical indicators (RSI, ADX, Z-Score).
  - `rl_env.py`: Gym environment for RL.

## 6. Troubleshooting
- **NaN Errors:** Ensure your `timeframe` and `limit` fetches enough data for indicators to calculate (e.g., RSI 14 requires at least 14 candles).
- **Order Errors:** Check `logs/` for API error messages (e.g., "Insufficient Margin").
