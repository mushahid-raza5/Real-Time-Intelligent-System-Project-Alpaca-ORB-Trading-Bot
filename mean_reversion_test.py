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

# 2. Recalculate Indicators (Bollinger Bands)
data['middle_band'] = data['close'].rolling(window=20).mean()
data['std_dev'] = data['close'].rolling(window=20).std()
data['lower_band'] = data['middle_band'] - (data['std_dev'] * 2)

# 3. Setup the $100k Competition Bank Account
starting_cash = 100000.00
cash = starting_cash
shares_owned = 0
total_trades = 0
winning_trades = 0

print("=======================================")
print("🧪 RUNNING 7-DAY MEAN REVERSION BACKTEST ($100K)...")
print("=======================================\n")

# 4. The Time Machine
for index, row in data.iterrows():
    # Skip the first 20 minutes because the math will be NaN
    if pd.isna(row['middle_band']):
        continue

    current_price = row['close']
    lower = row['lower_band']
    middle = row['middle_band']

    # THE BUY LOGIC: Price drops below Lower Band
    if current_price < lower and shares_owned == 0:
        shares_owned = int(cash / current_price) # Go ALL IN
        cash = cash - (shares_owned * current_price)
        buy_price = current_price

    # THE SELL LOGIC: Price bounces back to the Middle Band
    elif current_price >= middle and shares_owned > 0:
        cash = cash + (shares_owned * current_price)
        total_trades += 1
        if current_price > buy_price:
            winning_trades += 1
        shares_owned = 0 

# 5. Final Results
final_portfolio_value = cash + (shares_owned * data.iloc[-1]['close'])
total_profit = final_portfolio_value - starting_cash

print("=======================================")
print("📊 MEAN REVERSION ($100K) RESULTS")
print("=======================================")
print(f"Starting Balance:  ${starting_cash:.2f}")
print(f"Final Balance:     ${final_portfolio_value:.2f}")
print(f"Total Profit/Loss: ${total_profit:.2f}")
print(f"Total Trades Made: {total_trades}")

if total_trades > 0:
    win_rate = (winning_trades / total_trades) * 100
    print(f"Win Rate:          {win_rate:.1f}%")