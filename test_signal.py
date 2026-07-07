"""Manual smoke test for Setup A CE signal generation."""

from banknifty_algo.models.candle import Candle
from banknifty_algo.strategy.setup_a import (
    SetupAMarketData,
    evaluate_call_entry,
)


data = SetupAMarketData(
    ema20_1h=52000,
    ema50_1h=51800,
    ema20_15m=52050,
    ema50_15m=51900,
    spot=52100,
    vwap=52020,
    supertrend_direction=1,
    pcr=1.3,
    rsi=62,
    candle_15m=Candle(
        open=52080,
        high=52120,
        low=52040,
        close=52100,
        volume=250000,
    ),
    candle_5m=Candle(
        open=52100,
        high=52150,
        low=52080,
        close=52130,
        volume=150000,
    ),
    previous_5m=Candle(
        open=52070,
        high=52100,
        low=52060,
        close=52090,
        volume=100000,
    ),
    average_10_candle_volume=100000,
)

result = evaluate_call_entry(data)

print(result)
