import pandas as pd
import numpy as np
from engine import evaluate_strategy

def donchian_logic(df, window=20):
    """
    Donchian Channels Breakout Strategy (Turtle Trading Logic)
    - Buys (1.0) when price breaks the 20-period highest high.
    - Sells (0.0) when price breaks the 20-period lowest low.
    """
    # 1. Calculate the Highest High and Lowest Low
    # We MUST use .shift(1) here. If we don't, the current candle's high becomes 
    # the new max instantly, making it mathematically impossible to "break" the band.
    df['Upper_Band'] = df['high'].rolling(window=window).max().shift(1)
    df['Lower_Band'] = df['low'].rolling(window=window).min().shift(1)
    
    # 2. Calculate the Middle Band (useful for visualization, sometimes used as an early exit)
    df['Middle_Band'] = (df['Upper_Band'] + df['Lower_Band']) / 2
    
    # 3. Generate Signals (State Tracking)
    df['Signal'] = np.nan
    
    # BUY: Price breaks above the previous 20-candle high
    df.loc[df['close'] > df['Upper_Band'], 'Signal'] = 1.0  
    
    # SELL: Price breaks below the previous 20-candle low
    df.loc[df['close'] < df['Lower_Band'], 'Signal'] = 0.0  
    
    # Forward-fill to hold the position between triggers, start in cash (0.0)
    df['Signal'] = df['Signal'].ffill().fillna(0.0)
    
    return df

if __name__ == "__main__":
    evaluate_strategy(
        strategy_name="Donchian Breakout", 
        strategy_func=donchian_logic, 
        fee_rate=0.0025
    )