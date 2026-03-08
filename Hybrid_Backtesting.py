import pandas as pd
import numpy as np

# 1. Load the Data
data = pd.read_pickle("AAPL_market_data.pkl")
# --- NEW: THE 7-DAY SLICE ---
last_timestamp = data.index[-1]
seven_days_ago = last_timestamp - pd.Timedelta(days=7)
data = data[data.index >= seven_days_ago]

# 2. Recalculate Indicators (Just to be safe!)
data['fast_sma'] = data['close'].rolling(window=5).mean()
data['slow_sma'] = data['close'].rolling(window=20).mean()
data['middle_band'] = data['close'].rolling(window=20).mean()
data['std_dev'] = data['close'].rolling(window=20).std()
data['lower_band'] = data['middle_band'] - (data['std_dev'] * 2)

# 3. Setup the Simulation Bank Account
starting_cash = 10000.00
cash = starting_cash
shares_owned = 0
total_trades = 0
winning_trades = 0

print("=======================================")
print("🧪 RUNNING HYBRID STRATEGY BACKTEST...")
print("=======================================\n")

# 4. The Time Machine (Looping through history)
for index, row in data.iterrows():
    # Skip the first 20 days because the 20-day SMA will be NaN
    if pd.isna(row['slow_sma']):
        continue

    current_price = row['close']
    lower = row['lower_band']
    middle = row['middle_band'] # We need the middle band to know when to sell!
    date = index.strftime('%Y-%m-%d')

    # THE BUY LOGIC (Mean Reversion ONLY: Price drops below Lower Band)
    if current_price < lower and shares_owned == 0:
        # Buy as many shares as we can afford
        shares_owned = int(cash / current_price)
        cash = cash - (shares_owned * current_price)
        buy_price = current_price
        print(f"[{date}] 🟢 BOUGHT {shares_owned} shares at ${current_price:.2f}")

    # THE SELL LOGIC (Mean Reversion Exit: Price bounces back to the Middle Band)
    elif current_price >= middle and shares_owned > 0:
        cash = cash + (shares_owned * current_price)
        print(f"[{date}] 🔴 SOLD {shares_owned} shares at ${current_price:.2f}")
        
        # Track our Win/Loss rate
        total_trades += 1
        if current_price > buy_price:
            winning_trades += 1
            print("   -> Result: PROFIT 📈")
        else:
            print("   -> Result: LOSS 📉")
            
        shares_owned = 0 # Reset shares

# 5. Final Results
# If we still hold shares at the end of the 100 days, calculate their value
final_portfolio_value = cash + (shares_owned * data.iloc[-1]['close'])
total_profit = final_portfolio_value - starting_cash

print("\n=======================================")
print("📊 BACKTEST RESULTS")
print("=======================================")
print(f"Starting Balance:  ${starting_cash:.2f}")
print(f"Final Balance:     ${final_portfolio_value:.2f}")
print(f"Total Profit/Loss: ${total_profit:.2f}")
print(f"Total Trades Made: {total_trades}")

if total_trades > 0:
    win_rate = (winning_trades / total_trades) * 100
    print(f"Win Rate:          {win_rate:.1f}%")