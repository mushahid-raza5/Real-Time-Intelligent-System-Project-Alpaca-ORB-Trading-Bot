import pandas as pd

# 1. Open the "Pickle Jar" (Load your saved 100-day data)
# Make sure the filename matches what you saved earlier!
data = pd.read_pickle("AAPL_market_data.pkl")

print("Calculating Strategy Indicators...\n")

# ==========================================
# JUROR 1: MOMENTUM (Moving Averages)
# ==========================================
# Calculate the 5-day Fast SMA
data['fast_sma'] = data['close'].rolling(window=5).mean()

# Calculate the 20-day Slow SMA
data['slow_sma'] = data['close'].rolling(window=20).mean()


# ==========================================
# JUROR 2: MEAN REVERSION (Bollinger Bands)
# ==========================================
# 1. The Middle Band is just the 20-day SMA
data['middle_band'] = data['close'].rolling(window=20).mean()

# 2. Calculate the 20-day Standard Deviation
data['std_dev'] = data['close'].rolling(window=20).std()

# 3. Calculate Upper and Lower Bands
data['upper_band'] = data['middle_band'] + (data['std_dev'] * 2)
data['lower_band'] = data['middle_band'] - (data['std_dev'] * 2)

# Let's look at the most recent 5 days of our new super-smart dataset!
# We use .tail(5) to just see the bottom of the table.
print(data[['close', 'fast_sma', 'slow_sma', 'lower_band', 'upper_band']].tail(5))

# Get the absolute most recent values (the last row)
current_price = data['close'].iloc[-1]
current_fast_sma = data['fast_sma'].iloc[-1]
current_slow_sma = data['slow_sma'].iloc[-1]
current_lower_band = data['lower_band'].iloc[-1]

# Juror 1 Logic (Momentum)
momentum_buy = current_fast_sma > current_slow_sma

# Juror 2 Logic (Mean Reversion)
mean_reversion_buy = current_price < current_lower_band

# The Final Decision (Signal Confirmation!)
if momentum_buy and mean_reversion_buy:
    print("STRONG BUY SIGNAL! Executing trade...")
elif momentum_buy or mean_reversion_buy:
    print("WEAK BUY SIGNAL. Only one juror agrees. Holding cash.")
else:
    print("NO SIGNAL. Holding cash.")