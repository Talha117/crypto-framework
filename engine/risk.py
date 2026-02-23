def kelly_size(capital, win_rate, win_loss_ratio, config):
    """
    Calculates position size using the Kelly Criterion.
    f* = p - (q / b)
    where:
    f* is the fraction of the current bankroll to wager
    p is the probability of a win
    q is the probability of a loss (1 - p)
    b is the proportion of the bet gained with a win
    """
    if win_loss_ratio == 0:
        return 0
        
    kelly_fraction = win_rate - ((1 - win_rate) / win_loss_ratio)
    
    # Half-Kelly is often safer in practice to avoid ruin
    safe_fraction = kelly_fraction * 0.5
    
    # Cap at a maximum risk per trade to prevent catastrophic loss
    max_risk = config["trading"].get("max_risk_per_trade", 0.05)
    fraction = max(0, min(safe_fraction, max_risk))
    
    return capital * fraction

def position_size(capital, price, atr, config, win_rate=0.5, win_loss_ratio=1.5):

    risk_amount = capital * config["trading"]["risk_per_trade"]
    leverage = config["trading"]["leverage"]
    
    # If using Kelly
    if config.get("risk", {}).get("use_kelly", False):
        risk_amount = kelly_size(capital, win_rate, win_loss_ratio, config)

    stop_distance = atr
    if stop_distance == 0:
        return 0
        
    size = (risk_amount / stop_distance) * leverage
    contracts = size / price

    return max(contracts, 0)
