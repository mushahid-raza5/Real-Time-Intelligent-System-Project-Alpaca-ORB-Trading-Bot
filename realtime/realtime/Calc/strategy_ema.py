import pandas as pd
import numpy as np
# Import the engine we just built
from engine import evaluate_strategy

def ema_logic(df):
    """Defines the rules for the EMA strategy."""
    df['Fast_MA'] = df['close'].ewm(span=9, adjust=False).mean()
    df['Slow_MA'] = df['close'].ewm(span=21, adjust=False).mean()
    
    # The engine requires a 'Signal' column (1.0 = Long, 0.0 = Cash)
    df['Signal'] = np.where(df['Fast_MA'] > df['Slow_MA'], 1.0, 0.0)
    
    return df

if __name__ == "__main__":
    # Run the backtest using a 0.25% fee
    evaluate_strategy(
        strategy_name="9/21 EMA", 
        strategy_func=ema_logic, 
        fee_rate=0.0025 
    )