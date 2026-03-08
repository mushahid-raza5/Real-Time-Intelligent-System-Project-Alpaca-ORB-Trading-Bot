import os
from dotenv import load_dotenv
import alpaca_trade_api as tradeapi
from datetime import datetime, timedelta

load_dotenv()
api = tradeapi.REST(os.getenv('ALPACA_API_KEY'), os.getenv('ALPACA_SECRET_KEY'), 'https://paper-api.alpaca.markets', api_version='v2')

print("Fetching 100 days of 1-Minute SPY data. This might take 15-30 seconds...")

end_date = datetime.today()
start_date = end_date - timedelta(days=100)

spy_bars = api.get_bars(
    'SPY',
    tradeapi.TimeFrame.Minute,
    start=start_date.strftime('%Y-%m-%d'),
    end=end_date.strftime('%Y-%m-%d'),
    feed='iex'
).df

# Save it to a brand new pickle jar!
spy_bars.to_pickle("SPY_market_data.pkl")
print(f"Success! Downloaded {len(spy_bars)} rows of SPY data.")