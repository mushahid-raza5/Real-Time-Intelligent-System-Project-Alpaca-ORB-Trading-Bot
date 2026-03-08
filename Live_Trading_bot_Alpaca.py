import os
import time
from datetime import datetime
import pytz
from dotenv import load_dotenv
import alpaca_trade_api as tradeapi

# ==========================================
# 1. SETUP & AUTHENTICATION (Connecting to Dashboard)
# ==========================================
load_dotenv()
API_KEY = os.getenv('ALPACA_API_KEY')
API_SECRET = os.getenv('ALPACA_SECRET_KEY')
BASE_URL = 'https://paper-api.alpaca.markets'

# This line right here is what connects your Python code to your Alpaca Dashboard!
api = tradeapi.REST(API_KEY, API_SECRET, BASE_URL, api_version='v2')
symbol = 'SPY'

print("=======================================")
print("🤖 30-MINUTE ORB LIVE BOT INITIALIZED")
print("=======================================\n")

# ==========================================
# 2. STRATEGY VARIABLES
# ==========================================
trade_taken_today = False
orb_high = 0.0
orb_low = float('inf')
current_date = None

# ==========================================
# 3. THE LIVE EXECUTION LOOP
# ==========================================
while True:
    # Get current time in New York (EST/EDT)
    ny_time = datetime.now(pytz.timezone('America/New_York'))
    time_str = ny_time.strftime('%H:%M')
    date_str = ny_time.strftime('%Y-%m-%d')

    # NEW DAY RESET: Clear the trap every morning
    if date_str != current_date:
        current_date = date_str
        orb_high = 0.0
        orb_low = float('inf')
        trade_taken_today = False
        print(f"\n🌅 NEW TRADING DAY: {current_date}. Resetting ORB levels.")

    # Check if market is open (Monday-Friday, 09:30 to 16:00 EST)
    if ny_time.weekday() < 5 and '09:30' <= time_str <= '16:00':
        
        try:
            # Fetch the MOST RECENT 1-minute candle (Not historical data!)
            barset = api.get_bars(symbol, '1Min', limit=1).df
            if barset.empty:
                time.sleep(60)
                continue
            
            current_price = barset['close'].iloc[-1]
            current_high = barset['high'].iloc[-1]
            current_low = barset['low'].iloc[-1]

            # ---------------------------------------------------------
            # PHASE 1: The Watch (09:30 AM - 10:00 AM EST)
            # ---------------------------------------------------------
            if '09:30' <= time_str <= '10:00':
                if current_high > orb_high: orb_high = current_high
                if current_low < orb_low: orb_low = current_low
                print(f"[{time_str} EST] Mapping ORB... High: {orb_high:.2f} | Low: {orb_low:.2f} | Current: {current_price:.2f}")

            # ---------------------------------------------------------
            # PHASE 2: The Action (10:01 AM - 15:50 PM EST)
            # ---------------------------------------------------------
            elif '10:01' <= time_str <= '15:50':
                # Check your Alpaca Dashboard to see if we already own shares
                positions = api.list_positions()
                holding_spy = any([p.symbol == symbol for p in positions])

                # THE BUY LOGIC: Breakout ABOVE the morning ceiling!
                if current_price > orb_high and not holding_spy and not trade_taken_today:
                    account = api.get_account()
                    buying_power = float(account.buying_power)
                    qty_to_trade = int((buying_power * 0.95) / current_price) 

                    if qty_to_trade > 0:
                        print(f"🚀 [{time_str} EST] BREAKOUT! Buying {qty_to_trade} shares of {symbol} at ~{current_price}")
                        # THIS command sends the order to your Alpaca Dashboard!
                        api.submit_order(symbol=symbol, qty=qty_to_trade, side='buy', type='market', time_in_force='day')
                        trade_taken_today = True

                # THE STOP-LOSS LOGIC
                elif current_price < orb_low and holding_spy:
                    print(f"🛑 [{time_str} EST] STOP LOSS TRIGGERED! Selling {symbol} at ~{current_price}")
                    api.close_position(symbol)
                    time.sleep(60)

            # ---------------------------------------------------------
            # PHASE 3: The End of Day Exit (3:55 PM EST)
            # ---------------------------------------------------------
            elif time_str == '15:55':
                positions = api.list_positions()
                if any([p.symbol == symbol for p in positions]):
                    print(f"⏰ [{time_str} EST] END OF DAY. Selling all positions.")
                    api.close_position(symbol)
                    time.sleep(60)

        except Exception as e:
            print(f"⚠️ API Error: {e}")

    # Sleep for 60 seconds before checking the market again
    time.sleep(60)