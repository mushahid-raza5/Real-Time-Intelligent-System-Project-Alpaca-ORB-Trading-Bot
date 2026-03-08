import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from alpaca.data.historical import CryptoHistoricalDataClient # CHANGED
from alpaca.data.requests import CryptoBarsRequest # CHANGED
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

# --- CONFIGURATION ---
# IMPORTANT: Use environment variables for these in the future!
API_KEY = 'PKKLJUYCUE43S2UTPAPWUB7X4B'
SECRET_KEY = 'AGdfhShyDhgrY9H8hhXCYdqh4185ehJMQHqEG2neLUEF'
SYMBOL = 'BTC/USD' # CHANGED to Crypto Pair
DAYS_TO_TEST = 7

# Initialize Alpaca Crypto Data Client (CHANGED)
data_client = CryptoHistoricalDataClient(API_KEY, SECRET_KEY)

def get_historical_data(symbol, days):
    """Fetches historical 5-minute bars for the given symbol."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # CHANGED to CryptoBarsRequest
    request_params = CryptoBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame(5, TimeFrameUnit.Minute),
        start=start_date,
        end=end_date
    )
    
    # CHANGED to get_crypto_bars
    bars = data_client.get_crypto_bars(request_params)
    df = bars.df
    
    # Alpaca returns a multi-index (Symbol, Date), we drop the symbol index for plotting
    df = df.reset_index(level=0, drop=True) 
    return df

def run_backtest():
    print(f"Fetching {DAYS_TO_TEST} days of 5-minute data for {SYMBOL}...")
    df = get_historical_data(SYMBOL, DAYS_TO_TEST)
    
    # 1. Calculate 9 and 21 Exponential Moving Averages (EMA)
    df['EMA_9'] = df['close'].ewm(span=9, adjust=False).mean()
    df['EMA_21'] = df['close'].ewm(span=21, adjust=False).mean()
    
    # 2. Generate Trading Signals (1 for Long, 0 for Cash)
    df['Signal'] = np.where(df['EMA_9'] > df['EMA_21'], 1.0, 0.0)
    
    # Locate the exact 5-min candles the signal changes
    df['Buy_Signal'] = (df['Signal'].diff() == 1)
    df['Sell_Signal'] = (df['Signal'].diff() == -1)
    
    # 3. Calculate Returns per 5-minute candle
    df['Market_Return'] = df['close'].pct_change()
    df['Strategy_Return'] = df['Signal'].shift(1) * df['Market_Return']
    df = df.dropna()
    
    # 4. Calculate Cumulative Returns
    df['Cumulative_Market'] = (1 + df['Market_Return']).cumprod()
    df['Cumulative_Strategy'] = (1 + df['Strategy_Return']).cumprod()
    
    # --- OUTPUT RESULTS ---
    total_market_return = (df['Cumulative_Market'].iloc[-1] - 1) * 100
    total_strategy_return = (df['Cumulative_Strategy'].iloc[-1] - 1) * 100
    
    print("\n--- INTRADAY BACKTEST RESULTS ---")
    print(f"Buy and Hold {SYMBOL} Return:  {total_market_return:.2f}%")
    print(f"9/21 EMA Strategy Return: {total_strategy_return:.2f}%")
    
    # --- PLOTTING ---
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    
    # TOP PANEL: Price and Signals
    ax1.plot(df.index, df['close'], label=f'{SYMBOL} Price', color='black', alpha=0.4)
    ax1.plot(df.index, df['EMA_9'], label='9-EMA (Fast)', color='blue', alpha=0.6)
    ax1.plot(df.index, df['EMA_21'], label='21-EMA (Slow)', color='orange', alpha=0.6)
    
    # Scatter plot for Buy and Sell
    ax1.scatter(df.index[df['Buy_Signal']], df['close'][df['Buy_Signal']], 
                marker='^', color='green', s=80, label='Buy', zorder=5)
    ax1.scatter(df.index[df['Sell_Signal']], df['close'][df['Sell_Signal']], 
                marker='v', color='red', s=80, label='Sell', zorder=5)
    
    ax1.set_title(f'{SYMBOL} 5-Minute Chart: 9/21 EMA Crossover ({DAYS_TO_TEST} Days)')
    ax1.set_ylabel('Price ($)')
    ax1.legend()
    ax1.grid(True)
    
    # BOTTOM PANEL: Cumulative Returns
    ax2.plot(df.index, df['Cumulative_Market'], label=f'Buy & Hold ({SYMBOL})', color='blue')
    ax2.plot(df.index, df['Cumulative_Strategy'], label='EMA Strategy', color='orange')
    ax2.set_title('Cumulative Returns')
    ax2.set_xlabel('Date & Time')
    ax2.set_ylabel('Return (1.0 = 0%)')
    ax2.legend()
    ax2.grid(True)
    
    plt.tight_layout()
    plt.savefig('intraday_backtest.png')
    print("Chart saved as 'intraday_backtest.png'")
    plt.show()

if __name__ == "__main__":
    run_backtest()