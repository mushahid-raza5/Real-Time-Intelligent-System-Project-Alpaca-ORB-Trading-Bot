import pandas as pd
import os
from datetime import datetime, timedelta
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

API_KEY = 'PKKLJUYCUE43S2UTPAPWUB7X4B'
SECRET_KEY = 'AGdfhShyDhgrY9H8hhXCYdqh4185ehJMQHqEG2neLUEF'
SYMBOL = 'BTC/USD'
TOTAL_DAYS = 35

TIMEFRAMES = {
    '5Min': TimeFrame(5, TimeFrameUnit.Minute),
    '15Min': TimeFrame(15, TimeFrameUnit.Minute),
    '1Hour': TimeFrame(1, TimeFrameUnit.Hour)
}

def fetch_and_save_data():
    client = CryptoHistoricalDataClient(API_KEY, SECRET_KEY)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=TOTAL_DAYS)

    for label, tf_obj in TIMEFRAMES.items():
        file_name = f"BTC_USD_{TOTAL_DAYS}days_{label}.csv"
        
        if os.path.exists(file_name):
            print(f"{file_name} already exists. Skipping download.")
            continue
            
        print(f"Downloading {label} data...")
        request_params = CryptoBarsRequest(
            symbol_or_symbols=SYMBOL,
            timeframe=tf_obj,
            start=start_date,
            end=end_date
        )
        
        bars = client.get_crypto_bars(request_params)
        df = bars.df.reset_index(level=0, drop=True)
        df.to_csv(file_name)
        print(f"Saved {file_name}")

if __name__ == "__main__":
    fetch_and_save_data()
    print("Data ingestion complete. You do not need to run this again.")