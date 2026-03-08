import pandas as pd

# 1. Load the SPY Data
data = pd.read_pickle("SPY_market_data.pkl")

# --- THE 7-DAY SLICE ---
last_timestamp = data.index[-1]
seven_days_ago = last_timestamp - pd.Timedelta(days=7)
data = data[data.index >= seven_days_ago]
# -----------------------

# 2. Setup the Simulation Bank Account
starting_cash = 10000.00
cash = starting_cash
shares_owned = 0
total_trades = 0
winning_trades = 0

print("=======================================")
print("🧪 RUNNING 7-DAY VWAP BOUNCE BACKTEST...")
print("=======================================\n")

# 3. The Time Machine
for index, row in data.iterrows():
    current_price = row['close']
    current_vwap = row['vwap']
    
    # Skip if VWAP is exactly 0 (sometimes happens on the very first minute of the day)
    if current_vwap == 0:
        continue

    # THE BUY LOGIC: Price dips below Institutional Average (VWAP)
    if current_price < current_vwap and shares_owned == 0:
        shares_owned = int(cash / current_price)
        cash = cash - (shares_owned * current_price)
        buy_price = current_price

    # THE SELL LOGIC: Price recovers above VWAP
    elif current_price > current_vwap and shares_owned > 0:
        cash = cash + (shares_owned * current_price)
        
        total_trades += 1
        if current_price > buy_price:
            winning_trades += 1
            
        shares_owned = 0 

# 4. Final Results
final_portfolio_value = cash + (shares_owned * data.iloc[-1]['close'])
total_profit = final_portfolio_value - starting_cash

print("=======================================")
print("📊 VWAP BOUNCE RESULTS")
print("=======================================")
print(f"Starting Balance:  ${starting_cash:.2f}")
print(f"Final Balance:     ${final_portfolio_value:.2f}")
print(f"Total Profit/Loss: ${total_profit:.2f}")
print(f"Total Trades Made: {total_trades}")

if total_trades > 0:
    win_rate = (winning_trades / total_trades) * 100
    print(f"Win Rate:          {win_rate:.1f}%")