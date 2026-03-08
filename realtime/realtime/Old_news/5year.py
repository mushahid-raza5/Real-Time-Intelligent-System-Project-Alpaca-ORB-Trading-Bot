import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame

# --- CONFIGURATION ---
API_KEY = 'PKKLJUYCUE43S2UTPAPWUB7X4B'
SECRET_KEY = 'AGdfhShyDhgrY9H8hhXCYdqh4185ehJMQHqEG2neLUEF'
SYMBOL = 'SPY' 
YEARS_TO_TEST = 5

# Initialize Alpaca Data Client
data_client = StockHistoricalDataClient(API_KEY, SECRET_KEY)

def get_historical_data(symbol, years):
    """Fetches historical Daily bars for the given symbol."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=years*365)

    request_params = StockBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame.Day, 
        start=start_date,
        end=end_date
    )
    
    bars = data_client.get_stock_bars(request_params)
    df = bars.df
    df = df.reset_index(level=0, drop=True) 
    return df

def run_comparison_backtest():
    print(f"Fetching {YEARS_TO_TEST} years of Daily data for {SYMBOL}...")
    df = get_historical_data(SYMBOL, YEARS_TO_TEST)
    
    # 1. Calculate Simple Moving Averages (SMA)
    df['SMA_20'] = df['close'].rolling(window=20).mean()
    df['SMA_50'] = df['close'].rolling(window=50).mean()
    
    # 2. Calculate Exponential Moving Averages (EMA)
    df['EMA_20'] = df['close'].ewm(span=20, adjust=False).mean()
    df['EMA_50'] = df['close'].ewm(span=50, adjust=False).mean()
    
    # 3. Generate Trading Signals (1 for Long, 0 for Cash)
    df['SMA_Signal'] = np.where(df['SMA_20'] > df['SMA_50'], 1.0, 0.0)
    df['EMA_Signal'] = np.where(df['EMA_20'] > df['EMA_50'], 1.0, 0.0)
    
    # 4. Calculate Returns per Daily candle
    df['Market_Return'] = df['close'].pct_change()
    
    # Multiply market return by yesterday's signal
    df['SMA_Strategy_Return'] = df['SMA_Signal'].shift(1) * df['Market_Return']
    df['EMA_Strategy_Return'] = df['EMA_Signal'].shift(1) * df['Market_Return']
    
    # Drop rows with NaN values (the warm-up period for the 50-day SMA)
    df = df.dropna()
    
    # 5. Calculate Cumulative Returns
    df['Cumulative_Market'] = (1 + df['Market_Return']).cumprod()
    df['Cumulative_SMA'] = (1 + df['SMA_Strategy_Return']).cumprod()
    df['Cumulative_EMA'] = (1 + df['EMA_Strategy_Return']).cumprod()
    
    # --- OUTPUT RESULTS ---
    total_market_return = (df['Cumulative_Market'].iloc[-1] - 1) * 100
    total_sma_return = (df['Cumulative_SMA'].iloc[-1] - 1) * 100
    total_ema_return = (df['Cumulative_EMA'].iloc[-1] - 1) * 100
    
    print("\n--- 5-YEAR STRATEGY SHOWDOWN ---")
    print(f"1. Buy and Hold SPY:   {total_market_return:.2f}%")
    print(f"2. 20/50 EMA Strategy: {total_ema_return:.2f}%")
    print(f"3. 20/50 SMA Strategy: {total_sma_return:.2f}%")
    
    # --- PLOTTING ---
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    
    # TOP PANEL: Price
    ax1.plot(df.index, df['close'], label='SPY Price', color='black', alpha=0.6)
    ax1.set_title(f'SPY Daily Price ({YEARS_TO_TEST} Years)')
    ax1.set_ylabel('Price ($)')
    ax1.legend()
    ax1.grid(True)
    
    # BOTTOM PANEL: The Equity Curve Race
    ax2.plot(df.index, df['Cumulative_Market'], label='Buy & Hold', color='blue', alpha=0.5, linewidth=2)
    ax2.plot(df.index, df['Cumulative_SMA'], label='20/50 SMA Strategy', color='red', linewidth=2)
    ax2.plot(df.index, df['Cumulative_EMA'], label='20/50 EMA Strategy', color='green', linewidth=2)
    
    ax2.set_title('Cumulative Returns Comparison')
    ax2.set_xlabel('Date')
    ax2.set_ylabel('Return (1.0 = 0%)')
    ax2.legend()
    ax2.grid(True)
    
    plt.tight_layout()
    plt.savefig('sma_vs_ema_showdown.png')
    print("Chart saved as 'sma_vs_ema_showdown.png'")
    plt.show()

if __name__ == "__main__":
    run_comparison_backtest()