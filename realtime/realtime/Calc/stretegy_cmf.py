import pandas as pd
import numpy as np
from engine import evaluate_strategy

def cmf_logic(df, window=20):
    """
    Chaikin Money Flow (CMF) Strategy
    - Buys (1.0) when CMF is above 0 (Accumulation / Buying Pressure).
    - Sells (0.0) when CMF is below 0 (Distribution / Selling Pressure).
    """
    # 1. Calculate Money Flow Multiplier (MFM)
    # Formula: [(Close - Low) - (High - Close)] / (High - Low)
    # We add a tiny number to the divisor to prevent a "division by zero" error 
    # just in case a 5-minute candle has zero price movement (High == Low).
    divisor = df['high'] - df['low']
    divisor = np.where(divisor == 0, 0.00001, divisor)
    
    mfm = ((df['close'] - df['low']) - (df['high'] - df['close'])) / divisor
    
    # 2. Calculate Money Flow Volume (MFV)
    mfv = mfm * df['volume']
    
    # 3. Calculate Chaikin Money Flow (CMF)
    # 20-period sum of MFV divided by 20-period sum of Volume
    rolling_mfv_sum = mfv.rolling(window=window).sum()
    rolling_vol_sum = df['volume'].rolling(window=window).sum()
    
    df['CMF'] = rolling_mfv_sum / rolling_vol_sum
    
    # 4. Generate Signal
    # We buy when money is flowing IN (CMF > 0)
    df['Signal'] = np.where(df['CMF'] > 0, 1.0, 0.0)
    
    return df

if __name__ == "__main__":
    evaluate_strategy(
        strategy_name="Chaikin Money Flow", 
        strategy_func=cmf_logic, 
        fee_rate=0.0025
    )