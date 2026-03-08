import pandas as pd

# 1. Load the SPY Data
data = pd.read_pickle("SPY_market_data.pkl")
data.index = data.index.tz_convert('America/New_York')

# --- THE 7-DAY SLICE ---
last_timestamp = data.index[-1]
seven_days_ago = last_timestamp - pd.Timedelta(days=7)
data = data[data.index >= seven_days_ago]
# -----------------------

def run_orb_backtest(data, window_end, start_action, name):
    starting_cash = 100000.00
    cash = starting_cash
    shares_owned = 0
    total_trades = 0
    winning_trades = 0
    slippage_per_share = 0.01  # The real-world penalty

    orb_high = 0
    orb_low = float('inf')
    current_date = None
    trade_taken_today = False
    buy_price = 0

    for index, row in data.iterrows():
        time_str = index.strftime('%H:%M')
        date_str = index.strftime('%Y-%m-%d')
        current_price = row['close']
        
        if date_str != current_date:
            current_date = date_str
            orb_high = 0
            orb_low = float('inf')
            trade_taken_today = False
            if shares_owned > 0:
                cash += (shares_owned * current_price) - (shares_owned * slippage_per_share)
                shares_owned = 0

        # PHASE 1: The Watch 
        if '09:30' <= time_str <= window_end:
            if row['high'] > orb_high: orb_high = row['high']
            if row['low'] < orb_low: orb_low = row['low']
            continue

        # PHASE 2: The Action 
        if start_action <= time_str <= '15:50':
            if current_price > orb_high and shares_owned == 0 and not trade_taken_today:
                shares_owned = int(cash / (current_price + slippage_per_share)) 
                cash = cash - (shares_owned * current_price) - (shares_owned * slippage_per_share)
                buy_price = current_price
                trade_taken_today = True

            elif current_price < orb_low and shares_owned > 0:
                cash = cash + (shares_owned * current_price) - (shares_owned * slippage_per_share)
                total_trades += 1
                if current_price > buy_price: winning_trades += 1
                shares_owned = 0

        # PHASE 3: End of Day Sell 
        if time_str >= '15:55' and shares_owned > 0:
            cash = cash + (shares_owned * current_price) - (shares_owned * slippage_per_share)
            total_trades += 1
            if current_price > buy_price: winning_trades += 1
            shares_owned = 0

    # Final Evaluation
    if shares_owned > 0:
        final_portfolio_value = cash + (shares_owned * data.iloc[-1]['close']) - (shares_owned * slippage_per_share)
    else:
        final_portfolio_value = cash
        
    total_profit = final_portfolio_value - starting_cash
    
    print(f"=======================================")
    print(f"📊 {name}")
    print(f"=======================================")
    print(f"Final Balance:     ${final_portfolio_value:.2f}")
    print(f"Total Profit/Loss: ${total_profit:.2f}")
    print(f"Total Trades:      {total_trades}")
    if total_trades > 0:
        print(f"Win Rate:          {(winning_trades / total_trades) * 100:.1f}%\n")

print("\n🧪 RUNNING 7-DAY STRESS TESTS WITH $0.01 SLIPPAGE...\n")

# Run Case 1: 15-Minute ORB (9:30 - 9:45)
run_orb_backtest(data, '09:45', '09:46', "15-MINUTE ORB (7-DAY STRESS TEST)")

# Run Case 2: 30-Minute ORB (9:30 - 10:00)
run_orb_backtest(data, '10:00', '10:01', "30-MINUTE ORB (7-DAY STRESS TEST)")