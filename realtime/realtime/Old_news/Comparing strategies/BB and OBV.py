import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

# --- CONFIGURATION ---
API_KEY = 'PKKLJUYCUE43S2UTPAPWUB7X4B'
SECRET_KEY = 'AGdfhShyDhgrY9H8hhXCYdqh4185ehJMQHqEG2neLUEF'
SYMBOL = 'BTC/USD' 
WEEKS_TO_TEST = 5

# Initialize Alpaca Crypto Data Client
data_client = CryptoHistoricalDataClient(API_KEY, SECRET_KEY)

def get_crypto_historical_data(symbol, weeks):
    """Fetches historical 1-hour bars. Adds 3 days of buffer for indicator warmup."""
    days_to_fetch = (weeks * 7) + 3 
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_to_fetch)

    request_params = CryptoBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame(1, TimeFrameUnit.Hour), 
        start=start_date,
        end=end_date
    )
    
    bars = data_client.get_crypto_bars(request_params)
    df = bars.df
    df = df.reset_index(level=0, drop=True) 
    
    # Alpaca time index is timezone-aware, ensure it's set as the index for slicing
    if 'timestamp' in df.columns:
        df.set_index('timestamp', inplace=True)
        
    return df

def apply_bollinger_bands(df):
    """Volatility Strategy: Mean-reversion using 20-period Bollinger Bands."""
    df = df.copy()
    df['SMA_20'] = df['close'].rolling(window=20).mean()
    df['STD_20'] = df['close'].rolling(window=20).std()
    df['Upper_Band'] = df['SMA_20'] + (df['STD_20'] * 2)
    df['Lower_Band'] = df['SMA_20'] - (df['STD_20'] * 2)
    
    df['Signal'] = np.nan
    df.loc[df['close'] < df['Lower_Band'], 'Signal'] = 1.0 # Buy oversold
    df.loc[df['close'] > df['Upper_Band'], 'Signal'] = 0.0 # Sell overbought
    df['Signal'] = df['Signal'].ffill().fillna(0)
    
    df['Strategy_Return'] = df['Signal'].shift(1) * df['close'].pct_change()
    return df

def apply_obv(df):
    """Volume Strategy: 20-period OBV crossover."""
    df = df.copy()
    daily_return = df['close'].diff()
    direction = np.where(daily_return > 0, 1, np.where(daily_return < 0, -1, 0))
    df['OBV'] = (direction * df['volume']).cumsum()
    df['OBV_SMA'] = df['OBV'].rolling(window=20).mean()
    
    df['Signal'] = np.where(df['OBV'] > df['OBV_SMA'], 1.0, 0.0)
    df['Strategy_Return'] = df['Signal'].shift(1) * df['close'].pct_change()
    return df

def calculate_weekly_performance(df, strategy_name, weeks=5):
    """Slices the dataframe into 7-day chunks and calculates discrete returns."""
    results = []
    end_time = df.index.max()
    
    for i in range(weeks):
        # Work backwards from the most recent data
        week_end = end_time - timedelta(days=7*i)
        week_start = week_end - timedelta(days=7)
        
        # Slice the specific week
        weekly_df = df[(df.index > week_start) & (df.index <= week_end)]
        
        if len(weekly_df) < 2:
            continue
            
        # Calculate isolated returns for this 7-day window
        market_ret = (weekly_df['close'].iloc[-1] / weekly_df['close'].iloc[0]) - 1
        strat_ret = (1 + weekly_df['Strategy_Return']).cumprod().iloc[-1] - 1
        
        results.append({
            'Week': f"Week {weeks - i}", # Label chronologically (Week 1 is oldest)
            'Market_Return': market_ret * 100,
            f'{strategy_name}_Return': strat_ret * 100
        })
        
    # Return chronologically sorted dataframe
    return pd.DataFrame(results)[::-1].reset_index(drop=True)

def run_weekly_comparison():
    print(f"Fetching data and calculating indicators for the last {WEEKS_TO_TEST} weeks...")
    df_raw = get_crypto_historical_data(SYMBOL, WEEKS_TO_TEST)
    
    # Apply indicators to the ENTIRE dataset to prevent warm-up NaN issues
    df_bb = apply_bollinger_bands(df_raw)
    df_obv = apply_obv(df_raw)
    
    # Calculate discrete weekly chunks
    bb_results = calculate_weekly_performance(df_bb, 'Bollinger', WEEKS_TO_TEST)
    obv_results = calculate_weekly_performance(df_obv, 'OBV', WEEKS_TO_TEST)
    
    # Merge results for a clean summary
    summary_df = pd.merge(bb_results, obv_results[['Week', 'OBV_Return']], on='Week')
    
    print("\n--- INDIVIDUAL WEEKLY RETURNS (%) ---")
    print(summary_df.round(2).to_string(index=False))
    
    # Calculate Averages
    avg_market = summary_df['Market_Return'].mean()
    avg_bb = summary_df['Bollinger_Return'].mean()
    avg_obv = summary_df['OBV_Return'].mean()
    
    print("\n--- AVERAGE RETURN PER 7-DAY PERIOD ---")
    print(f"Buy & Hold (BTC): {avg_market:.2f}%")
    print(f"Bollinger Bands:  {avg_bb:.2f}%")
    print(f"OBV Crossover:    {avg_obv:.2f}%")
    
    # --- PLOTTING ---
    labels = summary_df['Week']
    x = np.arange(len(labels))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    ax.bar(x - width, summary_df['Market_Return'], width, label='Buy & Hold', color='gray')
    ax.bar(x, summary_df['Bollinger_Return'], width, label='Bollinger Bands', color='blue')
    ax.bar(x + width, summary_df['OBV_Return'], width, label='OBV Strategy', color='green')
    
    # Add Average Lines
    ax.axhline(avg_market, color='gray', linestyle='--', alpha=0.7)
    ax.axhline(avg_bb, color='blue', linestyle='--', alpha=0.7)
    ax.axhline(avg_obv, color='green', linestyle='--', alpha=0.7)
    
    ax.set_ylabel('Weekly Return (%)')
    ax.set_title(f'1-Week Strategy Performance Comparison ({WEEKS_TO_TEST} Independent Trials)')
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.savefig('weekly_strategy_comparison.png')
    print("\nBar chart saved as 'weekly_strategy_comparison.png'")
    plt.show()

if __name__ == "__main__":
    run_weekly_comparison()