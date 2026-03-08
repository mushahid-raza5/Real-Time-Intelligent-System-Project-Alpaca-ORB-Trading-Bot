import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# Use the 1-Hour data for the cleanest "big picture" view
FILE_NAME = "BTC_USD_35days_1Hour.csv"
WEEKS = 5

def plot_5_weeks():
    if not os.path.exists(FILE_NAME):
        print(f"Error: {FILE_NAME} not found. Run your fetch script first!")
        return

    # FIXED: Changed read_index to read_csv
    df = pd.read_csv(FILE_NAME, parse_dates=['timestamp'])
    df.set_index('timestamp', inplace=True)
    
    start_time = df.index[0]
    
    fig, axes = plt.subplots(WEEKS, 1, figsize=(12, 18), sharex=False)
    
    for i in range(WEEKS):
        week_start = start_time + pd.Timedelta(days=i * 7)
        week_end = start_time + pd.Timedelta(days=(i + 1) * 7)
        
        # Slicing the data
        if i == WEEKS - 1:
            week_df = df.loc[week_start:]
        else:
            week_df = df.loc[week_start:week_end - pd.Timedelta(milliseconds=1)]
        
        if week_df.empty:
            continue

        # Calculate weekly return
        ret = ((week_df['close'].iloc[-1] / week_df['close'].iloc[0]) - 1) * 100
        
        ax = axes[i]
        ax.plot(week_df.index, week_df['close'], color='blue', linewidth=1.5)
        
        # Status Labeling
        status = "BULLISH" if ret > 0 else "BEARISH"
        color = 'darkgreen' if ret > 0 else 'darkred'
        
        ax.set_title(f"WEEK {i+1}: {status} ({ret:.2f}%) | {week_start.date()} to {week_end.date()}", 
                     fontsize=14, fontweight='bold', color=color)
        ax.grid(True, alpha=0.3)
        ax.set_ylabel("Price ($)")
        
    plt.tight_layout()
    plt.savefig("BTC_5_Week_Regime_Analysis.png")
    print("Regime Analysis saved as 'BTC_5_Week_Regime_Analysis.png'")
    plt.show()

if __name__ == "__main__":
    plot_5_weeks()