# Algorithmic Trading System: SPY Opening Range Breakout Bot + BTC Strategy Lab

University of Chicago, Real-Time Intelligent Systems (2026). An automated intraday trading bot for SPY on Alpaca's paper-trading API, plus a backtesting engine that compares eight technical strategies on Bitcoin across three timeframes, with trading fees.

**Paper trading only.** No real money is used, and nothing here is investment advice.

---

## 1. SPY 30-Minute Opening Range Breakout (`spy_orb/`)

### Strategy
- **09:30–10:00 ET:** stay in cash and record the high ("ceiling") and low ("floor") of the first 30 minutes.
- **After 10:00:** if price breaks above the ceiling, buy SPY with 95% of buying power (market order).
- **Risk control:** stop-loss if price falls below the floor; at most one trade per day; close everything at 15:55 so nothing is held overnight.

### Live bot
`live_orb_bot.py` polls the latest 1-minute bar every 60 seconds through the Alpaca REST API (v2), tracks the opening range, submits orders, and catches API errors so a dropped connection does not stop the bot.

### Backtesting
Before going live, several intraday strategies were backtested on 1-minute bars, with a $0.01-per-share slippage penalty to mimic real execution costs:

| Script | Strategy |
|---|---|
| `orb_backtest.py`, `orb_slippage_stress_test.py` | 15- and 30-minute opening range breakout |
| `buy_and_hold_backtest.py` | Buy-and-hold benchmark |
| `mean_reversion_backtest.py` | Bollinger Band mean reversion |
| `zscore_backtest.py` | 60-minute rolling z-score |
| `vwap_backtest.py` | VWAP bounce |
| `sma_crossover_backtest.py`, `hybrid_backtest.py`, `hybrid_signal_check.py` | SMA crossover and a momentum + mean-reversion hybrid |

**Result (7-day test, $100,000 paper account):** buy-and-hold lost $949.62, while the 30-minute ORB made $984.48 after slippage, with a 75% win rate, by staying in cash on down days. Mean reversion and z-score strategies lost money in the falling market, and strategies that traded 10+ times a day had their gains wiped out by costs. This is one week of data, so it shows how the strategy behaves, not a proven long-term edge. Full write-up: [`docs/ORB_trading_system_report.pdf`](docs/ORB_trading_system_report.pdf).

---

## 2. BTC Strategy Lab (`btc_strategy_lab/`)

A small backtesting engine (`strategies/engine.py`) that runs any strategy that outputs a long/cash signal, splits 35 days of BTC/USD data into five weekly windows, and reports weekly returns with and without a 0.25% fee per trade. Eight strategies were tested on 5-minute, 15-minute and 1-hour bars.

**Average weekly return after fees:**

| Strategy | 5-min | 15-min | 1-hour |
|---|---|---|---|
| Buy and hold (benchmark) | −5.5% | −5.5% | −5.8% |
| ATR breakout | −6.1% | −2.5% | **−1.7%** |
| Donchian breakout | −8.5% | −3.4% | **−1.7%** |
| 9/21 SMA crossover | −24.7% | −10.6% | −3.1% |
| 9/21 EMA crossover | −24.7% | −10.1% | −3.5% |
| OBV momentum | −26.2% | −11.1% | −4.6% |
| Chaikin Money Flow | −28.1% | −11.4% | −4.4% |
| Bollinger Bands | −11.1% | −7.8% | −5.3% |

**Takeaways:** BTC fell during the test window, so no strategy made money after fees. Breakout strategies on 1-hour bars lost the least, about a third of buy-and-hold. Fees, not signal quality, decided the short timeframes: on 5-minute bars the 9/21 EMA crossover lost about 4% a week before fees but about 25% after them. Raw numbers are in `strategy_results_summary.csv`, and each strategy has a week-1 equity plot.

![BTC regime analysis](btc_strategy_lab/BTC_5_Week_Regime_Analysis.png)

`early_experiments/` keeps the first prototypes (SMA/EMA comparisons, a 5-year SMA study, data-source tests, and a threading race-condition exercise).

---

## Run it yourself

You need your own free Alpaca **paper-trading** account and API keys.

```bash
pip install -r requirements.txt
cp .env.example .env        # then put your own paper keys in .env
```

The scripts read `ALPACA_API_KEY` and `ALPACA_SECRET_KEY` from the environment (the SPY scripts also load `.env`).

**SPY bot**
```bash
cd spy_orb
python download_spy.py                 # 100 days of 1-minute SPY bars -> SPY_market_data.pkl
python orb_slippage_stress_test.py     # backtest the 15- and 30-minute ORB
python live_orb_bot.py                 # run the bot against the paper account
```
`fetch_minute_bars.py` downloads bars for any symbol (set `symbol`, e.g. `AAPL` for the SMA and hybrid scripts).

**BTC lab**
```bash
cd btc_strategy_lab
python strategies/1_fetch_data.py      # 35 days of BTC/USD bars (5-min, 15-min, 1-hour)
python strategies/strategy_atr.py      # any strategy_*.py; results append to strategy_results_summary.csv
```

## Tech
Python, pandas, NumPy, Matplotlib, Alpaca Trading API (`alpaca-trade-api`, `alpaca-py`), pytz, python-dotenv.
