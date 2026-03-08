import pandas as pd
import numpy as np

# 1. Load the SPY Data
data = pd.read_pickle("SPY_market_data.pkl")

# Convert UTC time to New York time (EST/EDT)
data.index = data.index.tz_convert('America/New_York')

# --- THE 7-DAY SLICE ---
last_timestamp = data.index[-1]
seven_days_ago = last_timestamp - pd.Timedelta(days=7)
data = data[data.index >= seven_days_ago]
# -----------------------

# 2. Setup the $100k Competition Bank Account
starting_cash = 100000.00
cash = starting_cash
shares_owned = 0
total_trades = 0
winning_trades = 0

orb_high = 0
orb_low = float('inf')
current_date = None
trade_taken_today = False

print("=======================================")
print("🧪 RUNNING 7-DAY ORB BACKTEST ($100K)...")
print("=======================================\n")

# 3. The Time Machine
for index, row in data.iterrows():
    time_str = index.strftime('%H:%M')
    date_str = index.strftime('%Y-%m-%d')
    current_price = row['close']
    
    # NEW DAY RESET: Clear the trap every morning
    if date_str != current_date:
        current_date = date_str
        orb_high = 0
        orb_low = float('inf')
        trade_taken_today = False
        
        # If we somehow held shares overnight, sell them immediately
        if shares_owned > 0:
            cash += (shares_owned * current_price)
            shares_owned = 0

    # PHASE 1: The Watch (9:30 AM - 10:00 AM) - Record the ceiling and floor
    if '09:30' <= time_str <= '10:00':
        if row['high'] > orb_high:
            orb_high = row['high']
        if row['low'] < orb_low:
            orb_low = row['low']
        continue

    # PHASE 2: The Action (10:01 AM - 3:50 PM)
    if '10:01' <= time_str <= '15:50':
        # THE BUY LOGIC: Breakout ABOVE the morning ceiling!
        if current_price > orb_high and shares_owned == 0 and not trade_taken_today:
            shares_owned = int(cash / current_price) # Go ALL IN
            cash = cash - (shares_owned * current_price)
            buy_price = current_price
            trade_taken_today = True # Only 1 trade per day!

        # THE STOP-LOSS LOGIC: The breakout failed, price crashed below the floor
        elif current_price < orb_low and shares_owned > 0:
            cash = cash + (shares_owned * current_price)
            total_trades += 1
            if current_price > buy_price: winning_trades += 1
            shares_owned = 0

    # PHASE 3: The End of Day Exit (3:55 PM) - Sell everything before the bell
    if time_str >= '15:55' and shares_owned > 0:
        cash = cash + (shares_owned * current_price)
        total_trades += 1
        if current_price > buy_price: winning_trades += 1
        shares_owned = 0

# 4. Final Results
final_portfolio_value = cash + (shares_owned * data.iloc[-1]['close'])
total_profit = final_portfolio_value - starting_cash

print("=======================================")
print("📊 ORB ($100K) RESULTS")
print("=======================================")
print(f"Starting Balance:  ${starting_cash:.2f}")
print(f"Final Balance:     ${final_portfolio_value:.2f}")
print(f"Total Profit/Loss: ${total_profit:.2f}")
print(f"Total Trades Made: {total_trades}")

if total_trades > 0:
    win_rate = (winning_trades / total_trades) * 100
    print(f"Win Rate:          {win_rate:.1f}%")