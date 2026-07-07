"""Manual smoke test for a deliberately invalid Setup A CE signal."""

from banknifty_algo.models.candle import Candle
from banknifty_algo.strategy.setup_a import (
    SetupAMarketData,
    evaluate_call_entry,
)


data = SetupAMarketData(
    ema20_1h=51800,
    ema50_1h=52000,
    ema20_15m=51900,
    ema50_15m=52100,
    spot=51900,
    vwap=52000,
    supertrend_direction=-1,
    pcr=1.3,
    rsi=80,
    candle_15m=Candle(
        open=51920,
        high=51950,
        low=51850,
        close=51900,
        volume=120000,
    ),
    candle_5m=Candle(
        open=51900,
        high=51920,
        low=51800,
        close=51860,
        volume=50000,
    ),
    previous_5m=Candle(
        open=51960,
        high=52000,
        low=51790,
        close=51900,
        volume=100000,
    ),
    average_10_candle_volume=100000,
)

result = evaluate_call_entry(data)

print(result)
