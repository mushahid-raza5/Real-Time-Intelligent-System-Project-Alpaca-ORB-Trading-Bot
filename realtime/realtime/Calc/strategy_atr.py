import pandas as pd
import numpy as np
from engine import evaluate_strategy

def atr_logic(df):
    """
    ATR Channel Breakout Strategy (Trend Following)
    - Buys (1.0) when price breaks above the Upper ATR Band.
    - Sells (0.0) when price breaks below the Lower ATR Band.
    """
    # 1. Calculate True Range (TR)
    # TR is the greatest of: Current High-Low, Current High - Prev Close, Current Low - Prev Close
    df['H-L'] = df['high'] - df['low']
    df['H-PC'] = abs(df['high'] - df['close'].shift(1))
    df['L-PC'] = abs(df['low'] - df['close'].shift(1))
    
    # Calculate the max of those three to get the True Range for each candle
    df['TR'] = df[['H-L', 'H-PC', 'L-PC']].max(axis=1)
    
    # 2. Calculate the 14-period ATR (Average of the True Range)
    df['ATR'] = df['TR'].rolling(window=14).mean()
    
    # 3. Create the Channel using a 20-period SMA as the baseline
    df['SMA_20'] = df['close'].rolling(window=20).mean()
    
    # We use a multiplier of 2 for the ATR. If the price breaks this, it's an abnormally strong move.
    df['Upper_Band'] = df['SMA_20'] + (df['ATR'] * 2)
    df['Lower_Band'] = df['SMA_20'] - (df['ATR'] * 2)
    
    # 4. Generate Signals (State Tracking)
    df['Signal'] = np.nan
    
    # BUY: Price closes above the upper band (Strong upward momentum)
    df.loc[df['close'] > df['Upper_Band'], 'Signal'] = 1.0  
    
    # SELL: Price closes below the lower band (Trend is dying or reversing)
    df.loc[df['close'] < df['Lower_Band'], 'Signal'] = 0.0  
    
    # Forward-fill to hold the position between triggers, start in cash (0.0)
    df['Signal'] = df['Signal'].ffill().fillna(0.0)
    
    return df

if __name__ == "__main__":
    evaluate_strategy(
        strategy_name="ATR Breakout", 
        strategy_func=atr_logic, 
        fee_rate=0.0025
    )