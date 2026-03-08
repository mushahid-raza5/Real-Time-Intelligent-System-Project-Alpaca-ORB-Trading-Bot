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
SYMBOL = 'SPY' # The S&P 500 ETF
YEARS = 5


data_client = StockHistoricalDataClient(API_KEY, SECRET_KEY)

def get_historical_data(symbol, years):
    """Fetches historical daily bars for the given symbol."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=years*365)

    request_params = StockBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame.Day,
        start=start_date,
        end=end_date
    )
    
    # Fetch data and convert to a Pandas DataFrame
    bars = data_client.get_stock_bars(request_params)
    df = bars.df
    
    # Alpaca returns a multi-index (Symbol, Date), we drop the symbol index for plotting
    df = df.reset_index(level=0, drop=True) 
    return df

def run_backtest():
    print(f"Fetching {YEARS} years of historical data for {SYMBOL}...")
    df = get_historical_data(SYMBOL, YEARS)
    
    # 1. Calculate Simple Moving Averages
    df['SMA_20'] = df['close'].rolling(window=20).mean()
    df['SMA_50'] = df['close'].rolling(window=50).mean()
    
    # 2. Generate Trading Signals (1 for Long, 0 for Cash)
    df['Signal'] = np.where(df['SMA_20'] > df['SMA_50'], 1.0, 0.0)
    
    # Locate the exact days the signal changes from 0 to 1 (Buy) or 1 to 0 (Sell)
    df['Buy_Signal'] = (df['Signal'].diff() == 1)
    df['Sell_Signal'] = (df['Signal'].diff() == -1)
    
    # 3. Calculate Returns
    df['Market_Return'] = df['close'].pct_change()
    df['Strategy_Return'] = df['Signal'].shift(1) * df['Market_Return']
    df = df.dropna()
    
    # 4. Calculate Cumulative Returns
    df['Cumulative_Market'] = (1 + df['Market_Return']).cumprod()
    df['Cumulative_Strategy'] = (1 + df['Strategy_Return']).cumprod()
    
    # --- PLOTTING ---
    # Create a figure with 2 subplots (Top: Price/Signals, Bottom: Returns)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    
    # TOP PANEL: Price and Buy/Sell Markers
    ax1.plot(df.index, df['close'], label='SPY Price', color='black', alpha=0.4)
    ax1.plot(df.index, df['SMA_20'], label='20-Day SMA', color='blue', alpha=0.6)
    ax1.plot(df.index, df['SMA_50'], label='50-Day SMA', color='orange', alpha=0.6)
    
    # Scatter plot for Buy (Green Up Triangle) and Sell (Red Down Triangle)
    ax1.scatter(df.index[df['Buy_Signal']], df['close'][df['Buy_Signal']], 
                marker='^', color='green', s=120, label='Buy', zorder=5)
    ax1.scatter(df.index[df['Sell_Signal']], df['close'][df['Sell_Signal']], 
                marker='v', color='red', s=120, label='Sell', zorder=5)
    
    ax1.set_title(f'SPY Price and SMA Crossover Signals ({YEARS} Years)')
    ax1.set_ylabel('Price ($)')
    ax1.legend()
    ax1.grid(True)
    
    # BOTTOM PANEL: Cumulative Returns
    ax2.plot(df.index, df['Cumulative_Market'], label='Buy & Hold (SPY)', color='blue')
    ax2.plot(df.index, df['Cumulative_Strategy'], label='SMA Strategy', color='orange')
    ax2.set_title('Cumulative Returns')
    ax2.set_xlabel('Date')
    ax2.set_ylabel('Return (1.0 = 0%)')
    ax2.legend()
    ax2.grid(True)
    
    plt.tight_layout()
    plt.savefig('5_year SMA 20 50.png')
    plt.show()

if __name__ == "__main__":
    run_backtest()
