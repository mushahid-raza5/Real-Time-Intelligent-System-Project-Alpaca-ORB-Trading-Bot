import pandas as pd
import numpy as np

# 1. Load the SPY Data
data = pd.read_pickle("SPY_market_data.pkl")
data.index = data.index.tz_convert('America/New_York')

# --- THE 7-DAY SLICE ---
last_timestamp = data.index[-1]
seven_days_ago = last_timestamp - pd.Timedelta(days=7)
data = data[data.index >= seven_days_ago]
# -----------------------

# 2. Recalculate Indicators (The Z-Score)
# We use a 60-minute window to measure the hourly "normal"
data['rolling_mean'] = data['close'].rolling(window=60).mean()
data['rolling_std'] = data['close'].rolling(window=60).std()
data['z_score'] = (data['close'] - data['rolling_mean']) / data['rolling_std']

# 3. Setup the $100k Competition Bank Account
starting_cash = 100000.00
cash = starting_cash
shares_owned = 0
total_trades = 0
winning_trades = 0

print("=======================================")
print("🧪 RUNNING 7-DAY Z-SCORE BACKTEST ($100K)...")
print("=======================================\n")

# 4. The Time Machine
for index, row in data.iterrows():
    # Skip the first 60 minutes because the math will be NaN
    if pd.isna(row['z_score']):
        continue

    current_price = row['close']
    current_z = row['z_score']

    # THE BUY LOGIC: Z-Score drops to -3.0 (Extreme mathematical panic)
    if current_z <= -3.0 and shares_owned == 0:
        shares_owned = int(cash / current_price) # Go ALL IN
        cash = cash - (shares_owned * current_price)
        buy_price = current_price

    # THE SELL LOGIC: Z-Score returns to 0 (Price bounced back to normal)
    elif current_z >= 0 and shares_owned > 0:
        cash = cash + (shares_owned * current_price)
        
        total_trades += 1
        if current_price > buy_price:
            winning_trades += 1
            
        shares_owned = 0 

# 5. Final Results
final_portfolio_value = cash + (shares_owned * data.iloc[-1]['close'])
total_profit = final_portfolio_value - starting_cash

print("=======================================")
print("📊 Z-SCORE ($100K) RESULTS")
print("=======================================")
print(f"Starting Balance:  ${starting_cash:.2f}")
print(f"Final Balance:     ${final_portfolio_value:.2f}")
print(f"Total Profit/Loss: ${total_profit:.2f}")
print(f"Total Trades Made: {total_trades}")

if total_trades > 0:
    win_rate = (winning_trades / total_trades) * 100
    print(f"Win Rate:          {win_rate:.1f}%")