import yfinance as yf
import pandas as pd

def fetch_kse100_history():
    ticker = "^KSE"
    print(f"Connecting to Yahoo Finance for {ticker}...")
    
    # Download the last 10 years of daily data
    # yfinance automatically handles the Adjusted Close for you
    kse_data = yf.download(ticker, period="10y", interval="1d")
    
    if kse_data.empty:
        print("Error: Yahoo Finance returned no data. They may be updating the ^KSE feed.")
        return None
        
    # Drop any rows with missing data (common with market holidays)
    kse_data = kse_data.dropna()
    
    print(f"Successfully downloaded {len(kse_data)} days of market history.")
    
    # Save to your local machine
    kse_data.to_csv("KSE100_10_Years.csv")
    print("Saved to 'KSE100_10_Years.csv'")
    
    return kse_data

# Run the pipeline
df = fetch_kse100_history()
print(df.tail())