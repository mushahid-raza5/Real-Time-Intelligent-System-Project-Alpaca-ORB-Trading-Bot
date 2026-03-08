import pandas as pd
from engine import evaluate_strategy

def buy_and_hold_logic(df):
    """
    Buy and Hold Strategy: 
    Stay 100% long (invested) from the first candle to the last.
    """
    # Setting the signal to 1.0 for every single row means the algorithm 
    # 'buys' immediately and never triggers a 'sell'.
    df['Signal'] = 1.0
    
    return df

if __name__ == "__main__":
    evaluate_strategy(
        strategy_name="Buy and Hold Benchmark", 
        strategy_func=buy_and_hold_logic, 
        fee_rate=0.0025
    )