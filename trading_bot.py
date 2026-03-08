import os
from dotenv import load_dotenv
import alpaca_trade_api as tradeapi
from datetime import datetime, timedelta 

# 1. Load the keys
load_dotenv()
API_KEY = os.getenv('ALPACA_API_KEY')
API_SECRET = os.getenv('ALPACA_SECRET_KEY')
BASE_URL = 'https://paper-api.alpaca.markets' 

# 2. Initialize the Alpaca API
api = tradeapi.REST(API_KEY, API_SECRET, BASE_URL, api_version='v2')

# 3. Request Market Data
symbol = 'SPY'
print(f"Fetching 100 days of 1-minute data for {symbol}...")

# 4. The Alpaca 15-Minute Rule!
# We set the end time to 15 minutes ago to avoid free-tier errors.
end_date = datetime.now() - timedelta(minutes=15)
start_date = end_date - timedelta(days=100)

# 5. Fetch the data using exact minute timestamps (RFC-3339 format)
bars = api.get_bars(
    symbol,
    tradeapi.TimeFrame.Minute,
    start=start_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
    end=end_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
    feed='iex' 
).df

# 6. Save (Pickle) the data to your disk
filename = f"{symbol}_market_data.pkl"
bars.to_pickle(filename)
print(f"Success! Data successfully saved to {filename}")