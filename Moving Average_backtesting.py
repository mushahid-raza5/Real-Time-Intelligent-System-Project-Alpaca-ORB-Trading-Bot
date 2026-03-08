import pandas as pd
import numpy as np

# 1. Load the Data
data = pd.read_pickle("AAPL_market_data.pkl")

# --- THE 7-DAY SLICE ---
last_timestamp = data.index[-1]
seven_days_ago = last_timestamp - pd.Timedelta(days=7)
data = data[data.index >= seven_days_ago]
# -----------------------

# 2. Recalculate Indicators (Momentum: Fast and Slow SMAs)
data['fast_sma'] = data['close'].rolling(window=5).mean()
data['slow_sma'] = data['close'].rolling(window=10).mean()

# 3. Setup the Simulation Bank Account
starting_cash = 10000.00
cash = starting_cash
shares_owned = 0
total_trades = 0
winning_trades = 0

print("=======================================")
print("🧪 RUNNING 7-DAY MOMENTUM BACKTEST...")
print("=======================================\n")

# 4. The Time Machine
for index, row in data.iterrows():
    # Skip the first 20 minutes because the 20-SMA will be NaN
    if pd.isna(row['slow_sma']):
        continue

    current_price = row['close']
    fast = row['fast_sma']
    slow = row['slow_sma']
    date = index.strftime('%Y-%m-%d %H:%M')

    # THE BUY LOGIC: Fast crosses ABOVE Slow
    if fast > slow and shares_owned == 0:
        shares_owned = int(cash / current_price)
        cash = cash - (shares_owned * current_price)
        buy_price = current_price
        # Optional: Comment out the print statement below if there are too many trades!
        # print(f"[{date}] 🟢 BOUGHT {shares_owned} shares at ${current_price:.2f}")

    # THE SELL LOGIC: Fast crosses BELOW Slow
    elif fast < slow and shares_owned > 0:
        cash = cash + (shares_owned * current_price)
        
        total_trades += 1
        if current_price > buy_price:
            winning_trades += 1
            # print(f"[{date}] 🔴 SOLD at ${current_price:.2f} -> PROFIT 📈")
        else:
            pass
            # print(f"[{date}] 🔴 SOLD at ${current_price:.2f} -> LOSS 📉")
            
        shares_owned = 0 

# 5. Final Results
final_portfolio_value = cash + (shares_owned * data.iloc[-1]['close'])
total_profit = final_portfolio_value - starting_cash

print("\n=======================================")
print("📊 7-DAY MOMENTUM RESULTS")
print("=======================================")
print(f"Starting Balance:  ${starting_cash:.2f}")
print(f"Final Balance:     ${final_portfolio_value:.2f}")
print(f"Total Profit/Loss: ${total_profit:.2f}")
print(f"Total Trades Made: {total_trades}")

if total_trades > 0:
    win_rate = (winning_trades / total_trades) * 100
    print(f"Win Rate:          {win_rate:.1f}%")