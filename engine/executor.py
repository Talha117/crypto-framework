import logging
import ccxt

logger = logging.getLogger(__name__)

class Executor:
    def __init__(self, exchange, config):
        self.exchange = exchange
        self.config = config
        self.symbol = config["trading"]["symbol"]
        self.position_size = config["execution"]["position_size"]
        self.leverage = config["trading"]["leverage"]
        
        # Set Leverage
        try:
            self.exchange.set_leverage(self.leverage, self.symbol)
        except Exception as e:
            logger.warning(f"Could not set leverage: {e}")

    def execute_order(self, signal, current_price, current_atr):
        """
        Executes an order based on the signal and manages TP/SL.
        """
        if not self.config["execution"]["live_trading"]:
            logger.info("Live trading is disabled. Skipping execution.")
            return

        try:
            # 1. Fetch Current Position
            # Use fetch_positions which should work with the exchange fix
            logger.info("Fetching current position...")
            positions = self.exchange.fetch_positions([self.symbol])
            logger.info(f"Positions: {positions}")
            current_pos = [p for p in positions if p['symbol'] == self.symbol]
            
            qty = float(current_pos[0]['contracts']) if current_pos else 0.0
            side = current_pos[0]['side'] if current_pos else None 
            entry_price = float(current_pos[0]['entryPrice']) if current_pos else 0.0

            # 2. Check TP/SL if we have a position
            if qty > 0:
                self._check_tp_sl(qty, side, entry_price, current_price)

            # 3. Execution Logic
            # Close if signal flips
            if (qty > 0 and side == 'long' and signal == -1):
                self._close_position(qty, 'sell')
                qty = 0 # Closed
            elif (qty > 0 and side == 'short' and signal == 1):
                self._close_position(qty, 'buy')
                qty = 0 # Closed

            # Open new position if flat and signal exists
            if qty == 0 and signal != 0:
                # Calculate Dynamic Position Size
                from engine.risk import position_size
                # Pass necessary params. config has kelly settings.
                # Assuming win_rate/ratio are defaults or calibrated.
                size_contracts = position_size(
                    capital=400, # TODO: Fetch actual balance via fetch_balance()['total']['USDT']
                    price=current_price,
                    atr=current_atr,
                    config=self.config
                )
                
                # Check for min notionals etc handled by exchange often, but be safe
                if size_contracts > 0:
                    trade_side = 'buy' if signal == 1 else 'sell'
                    self._open_order(trade_side, size_contracts)

        except Exception as e:
            logger.error(f"Error executing order: {e}")

    def _check_tp_sl(self, qty, side, entry_price, current_price):
        tp_pct = self.config["strategy"]["take_profit"]
        sl_pct = self.config["strategy"]["stop_loss"]
        
        if side == 'long':
            tp_price = entry_price * (1 + tp_pct)
            sl_price = entry_price * (1 - sl_pct)
            
            if current_price >= tp_price:
                logger.info(f"Take Profit triggered: Price {current_price} > {tp_price}")
                self._close_position(qty, 'sell')
            elif current_price <= sl_price:
                logger.info(f"Stop Loss triggered: Price {current_price} < {sl_price}")
                self._close_position(qty, 'sell')
                
        elif side == 'short':
            tp_price = entry_price * (1 - tp_pct)
            sl_price = entry_price * (1 + sl_pct)
            
            if current_price <= tp_price:
                logger.info(f"Take Profit triggered: Price {current_price} < {tp_price}")
                self._close_position(qty, 'buy')
            elif current_price >= sl_price:
                logger.info(f"Stop Loss triggered: Price {current_price} > {sl_price}")
                self._close_position(qty, 'buy')

    def _close_position(self, qty, side):
        logger.info(f"Closing position: {side.upper()} {qty} contracts")
        try:
            self.exchange.create_market_order(self.symbol, side, qty, params={"reduceOnly": True})
        except Exception as e:
            logger.error(f"Failed to close position: {e}")

    def _open_order(self, side, qty):
        logger.info(f"Opening position: {side.upper()} {qty} contracts")
        try:
            self.exchange.create_market_order(self.symbol, side, qty)
        except Exception as e:
            logger.error(f"Failed to open position: {e}")
