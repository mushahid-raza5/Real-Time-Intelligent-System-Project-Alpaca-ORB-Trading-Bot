import pandas as pd
import numpy as np
from engine import evaluate_strategy

def sma_logic(df):
    """
    Simple Moving Average (SMA) Crossover Strategy
    Buys when the 9-period SMA crosses above the 21-period SMA.
    Sells when it crosses below.
    """
    # 1. Calculate the Simple Moving Averages
    df['Fast_MA'] = df['close'].rolling(window=9).mean()
    df['Slow_MA'] = df['close'].rolling(window=21).mean()
    
    # 2. Generate Trading Signals (1.0 for Long, 0.0 for Cash)
    # np.where creates the signal instantly across the entire dataset
    df['Signal'] = np.where(df['Fast_MA'] > df['Slow_MA'], 1.0, 0.0)
    
    return df

if __name__ == "__main__":
    evaluate_strategy(
        strategy_name="9/21 SMA", 
        strategy_func=sma_logic, 
        fee_rate=0.0025
    )