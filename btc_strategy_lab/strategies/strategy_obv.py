import pandas as pd
import numpy as np
from engine import evaluate_strategy

def obv_logic(df):
    """
    On-Balance Volume (OBV) Momentum Strategy
    - Buys (1.0) when OBV crosses above its 21-period EMA.
    - Sells (0.0) when OBV crosses below its 21-period EMA.
    """
    # 1. Determine direction of price movement 
    # (1 for up, -1 for down, 0 for flat)
    # Using fillna(0) to handle the first row's NaN
    direction = np.sign(df['close'].diff().fillna(0))
    
    # 2. Calculate OBV: cumulative sum of volume multiplied by direction
    df['OBV'] = (df['volume'] * direction).cumsum()
    
    # 3. Calculate an EMA of the OBV to act as our dynamic signal line
    df['OBV_EMA'] = df['OBV'].ewm(span=21, adjust=False).mean()
    
    # 4. Generate Signal
    # We buy when the volume momentum is rising faster than its recent average
    df['Signal'] = np.where(df['OBV'] > df['OBV_EMA'], 1.0, 0.0)
    
    return df

if __name__ == "__main__":
    evaluate_strategy(
        strategy_name="OBV Momentum", 
        strategy_func=obv_logic, 
        fee_rate=0.0025
    )