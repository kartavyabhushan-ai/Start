import logging
import sys
import time
from .angel_interface import AngelInterface
from .sheets_interface import SheetsInterface
from . import config

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def process_data(angel, sheet_handler):
    # 1. Read Symbols from Sheet
    symbols = sheet_handler.read_symbols()
    if not symbols:
        logger.warning("No symbols found in the sheet.")
        return

    logger.info(f"Found {len(symbols)} symbols.")

    # 2. Get Token Map
    master_map = angel.get_instrument_master()

    # Map symbols to tokens
    token_list = []
    symbol_token_map = {}

    for s in symbols:
        if s in master_map:
            token = master_map[s]
            token_list.append(token)
            symbol_token_map[token] = s
        else:
            logger.warning(f"Symbol {s} not found in master map.")

    if not token_list:
        logger.warning("No valid tokens to fetch.")
        return

    # 3. Fetch Market Data
    logger.info("Fetching market data...")
    market_data_list = angel.get_market_data("FULL", token_list)

    # Create lookup for market data
    market_data_map = {item['symbolToken']: item for item in market_data_list}

    # 4. Process Logic
    final_results = []

    for symbol in symbols:
        token = master_map.get(symbol)
        d = market_data_map.get(token) if token else None

        if d:
            try:
                ltp = float(d.get('lastPrice', d.get('ltp', 0)))
                prev_close = float(d.get('prevClose', 0))
                volume = float(d.get('volume', 0))
                avg_price = float(d.get('avgPrice', ltp)) # Fallback to LTP if avgPrice missing

                # Logic from user script
                change = 0.0
                if prev_close > 0:
                    change = ((ltp - prev_close) / prev_close) * 100

                change_str = f"{change:.2f}%"

                trend = "BULLISH" if ltp > avg_price else "BEARISH"

                action = "WAIT"
                if ltp > avg_price and volume > config.VOLUME_THRESHOLD:
                    action = "🚀 SCALP BUY"

                vol_status = "🔥 HIGH" if volume > config.VOLUME_THRESHOLD else "NORMAL"

                # Columns: LTP, VWAP, Vol Spike, 1m Velocity, Nifty Sync, Trend, ACTION
                # Note: "1m Velocity" and "Nifty Sync" were hardcoded or simple in original script
                # Original: change + "%", "SYNCED"

                row = [
                    ltp,
                    avg_price,
                    vol_status,
                    change_str,
                    "SYNCED", # Hardcoded in original
                    trend,
                    action
                ]
                final_results.append(row)
            except Exception as e:
                logger.error(f"Error calculating for {symbol}: {e}")
                final_results.append(["ERROR", "-", "-", "-", "-", "-", "-"])
        else:
            final_results.append(["-", "-", "-", "-", "-", "-", "-"])

    # 5. Update Sheet
    sheet_handler.update_results(final_results)

def main():
    logger.info("Starting Angel One Scalper...")

    # Initialize Angel Interface
    angel = AngelInterface()
    if not angel.login():
        logger.error("Failed to login to Angel One. Exiting.")
        return

    # Initialize Sheets Interface
    try:
        sheet_handler = SheetsInterface()
    except Exception:
        logger.error("Failed to initialize Sheets Interface. Exiting.")
        return

    # Run Process
    process_data(angel, sheet_handler)
    logger.info("Run Complete.")

if __name__ == "__main__":
    main()
