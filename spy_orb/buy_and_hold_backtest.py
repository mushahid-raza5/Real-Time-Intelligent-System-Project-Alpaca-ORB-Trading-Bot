import pandas as pd

# 1. Load the SPY Data
data = pd.read_pickle("SPY_market_data.pkl")
data.index = data.index.tz_convert('America/New_York')

# --- THE 7-DAY SLICE ---
last_timestamp = data.index[-1]
seven_days_ago = last_timestamp - pd.Timedelta(days=7)
data = data[data.index >= seven_days_ago]
# -----------------------

# 2. Setup the $100k Competition Bank Account
starting_cash = 100000.00

print("=======================================")
print("🧪 RUNNING 7-DAY BUY & HOLD BACKTEST ($100K)...")
print("=======================================\n")

# 3. Execution: Buy on Minute 1 of the 7-Day Window
first_price = data.iloc[0]['close']
first_date = data.index[0].strftime('%Y-%m-%d %H:%M')

shares_owned = int(starting_cash / first_price)
remaining_cash = starting_cash - (shares_owned * first_price)

print(f"Day 1: Bought {shares_owned} shares of SPY at ${first_price:.2f} on {first_date}")

# 4. Execution: Evaluate on the Last Minute
last_price = data.iloc[-1]['close']
last_date = data.index[-1].strftime('%Y-%m-%d %H:%M')

final_portfolio_value = remaining_cash + (shares_owned * last_price)
total_profit = final_portfolio_value - starting_cash
market_return = ((last_price - first_price) / first_price) * 100

print("=======================================")
print("📊 BUY & HOLD 7-DAY ($100K) RESULTS")
print("=======================================")
print(f"Starting Balance:  ${starting_cash:.2f}")
print(f"Final Balance:     ${final_portfolio_value:.2f}")
print(f"Total Profit/Loss: ${total_profit:.2f}")
print(f"Total Return:      {market_return:.2f}%")