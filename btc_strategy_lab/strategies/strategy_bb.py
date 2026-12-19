import pandas as pd
import numpy as np
from engine import evaluate_strategy

def bb_logic(df):
    """
    Bollinger Bands Mean Reversion Strategy
    - Buys (1.0) when price closes below the Lower Band.
    - Sells (0.0) when price closes above the Upper Band.
    """
    # 1. Calculate the 20-period SMA and Standard Deviation
    df['SMA_20'] = df['close'].rolling(window=20).mean()
    df['Std_Dev'] = df['close'].rolling(window=20).std()
    
    # 2. Calculate Upper and Lower Bands (2 standard deviations away)
    df['Upper_Band'] = df['SMA_20'] + (df['Std_Dev'] * 2)
    df['Lower_Band'] = df['SMA_20'] - (df['Std_Dev'] * 2)
    
    # 3. Generate Signals using state tracking
    # We initialize with NaNs so we can forward-fill our state between signals.
    df['Signal'] = np.nan
    
    # Buy when price drops below the lower band (Oversold)
    df.loc[df['close'] < df['Lower_Band'], 'Signal'] = 1.0  
    
    # Sell when price jumps above the upper band (Overbought)
    df.loc[df['close'] > df['Upper_Band'], 'Signal'] = 0.0  
    
    # Forward-fill to hold the position between the buy and sell triggers
    # fillna(0.0) ensures we start in cash before the first signal fires
    df['Signal'] = df['Signal'].ffill().fillna(0.0)
    
    return df

if __name__ == "__main__":
    evaluate_strategy(
        strategy_name="Bollinger Bands", 
        strategy_func=bb_logic, 
        fee_rate=0.0025
    )