"""Setup A: trend continuation entry conditions."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from math import isfinite

from banknifty_algo.models.candle import Candle
from banknifty_algo.models.signal import SignalResult


SETUP_NAME = "Setup A"
SIGNAL_THRESHOLD = 7
EMA_TOUCH_TOLERANCE = 0.003
VOLUME_MULTIPLIER = 1.2


@dataclass(frozen=True, slots=True)
class SetupAMarketData:
    """Market data required to evaluate Setup A."""

    ema20_1h: float
    ema50_1h: float
    ema20_15m: float
    ema50_15m: float
    spot: float
    vwap: float
    supertrend_direction: int
    pcr: float
    rsi: float
    candle_15m: Candle
    candle_5m: Candle
    previous_5m: Candle
    average_10_candle_volume: float

    def __post_init__(self) -> None:
        """Validate data before strategy evaluation."""
        numeric_fields = (
            "ema20_1h",
            "ema50_1h",
            "ema20_15m",
            "ema50_15m",
            "spot",
            "vwap",
            "pcr",
            "rsi",
            "average_10_candle_volume",
        )
        for field_name in numeric_fields:
            value = getattr(self, field_name)
            if not isinstance(value, int | float) or not isfinite(value):
                raise ValueError(f"{field_name} must be a finite number")

        positive_fields = (
            "ema20_1h",
            "ema50_1h",
            "ema20_15m",
            "ema50_15m",
            "spot",
            "vwap",
            "average_10_candle_volume",
        )
        for field_name in positive_fields:
            if getattr(self, field_name) <= 0:
                raise ValueError(f"{field_name} must be positive")

        if self.rsi < 0 or self.rsi > 100:
            raise ValueError("rsi must be between 0 and 100")
        if self.pcr < 0:
            raise ValueError("pcr must be non-negative")
        if self.supertrend_direction not in {1, -1}:
            raise ValueError("supertrend_direction must be 1 or -1")


Condition = tuple[str, Callable[[SetupAMarketData], bool]]


def _within_tolerance(value: float, reference: float, tolerance: float) -> bool:
    """Return whether value is within a percentage tolerance of reference."""
    if reference <= 0:
        raise ValueError("reference must be positive")
    return abs(value - reference) / reference <= tolerance


def _score_conditions(
    data: SetupAMarketData,
    conditions: tuple[Condition, ...],
) -> list[str]:
    """Evaluate named conditions and return the names that passed."""
    return [name for name, predicate in conditions if predicate(data)]


CE_CONDITIONS: tuple[Condition, ...] = (
    ("1h EMA20 > EMA50", lambda data: data.ema20_1h > data.ema50_1h),
    ("15m EMA20 > EMA50", lambda data: data.ema20_15m > data.ema50_15m),
    ("Spot > VWAP", lambda data: data.spot > data.vwap),
    ("Supertrend bullish", lambda data: data.supertrend_direction == 1),
    ("PCR >= 1.2", lambda data: data.pcr >= 1.2),
    ("RSI < 70", lambda data: data.rsi < 70),
    (
        "15m low touched EMA20 within 0.3%",
        lambda data: _within_tolerance(
            data.candle_15m.low,
            data.ema20_15m,
            EMA_TOUCH_TOLERANCE,
        ),
    ),
    (
        "5m high > previous high",
        lambda data: data.candle_5m.high > data.previous_5m.high,
    ),
    (
        "5m volume > 1.2x 10-candle average",
        lambda data: data.candle_5m.volume
        > VOLUME_MULTIPLIER * data.average_10_candle_volume,
    ),
)

PE_CONDITIONS: tuple[Condition, ...] = (
    ("1h EMA20 < EMA50", lambda data: data.ema20_1h < data.ema50_1h),
    ("15m EMA20 < EMA50", lambda data: data.ema20_15m < data.ema50_15m),
    ("Spot < VWAP", lambda data: data.spot < data.vwap),
    ("Supertrend bearish", lambda data: data.supertrend_direction == -1),
    ("PCR <= 0.8", lambda data: data.pcr <= 0.8),
    ("RSI > 30", lambda data: data.rsi > 30),
    (
        "15m high touched EMA20 within 0.3%",
        lambda data: _within_tolerance(
            data.candle_15m.high,
            data.ema20_15m,
            EMA_TOUCH_TOLERANCE,
        ),
    ),
    (
        "5m low < previous low",
        lambda data: data.candle_5m.low < data.previous_5m.low,
    ),
    (
        "5m volume > 1.2x 10-candle average",
        lambda data: data.candle_5m.volume
        > VOLUME_MULTIPLIER * data.average_10_candle_volume,
    ),
)


def _build_result(direction: str, conditions_passed: list[str]) -> SignalResult:
    """Build a Setup A signal result from scored conditions."""
    score = len(conditions_passed)
    return SignalResult(
        signal=score >= SIGNAL_THRESHOLD,
        setup=SETUP_NAME,
        direction=direction if score >= SIGNAL_THRESHOLD else "NONE",
        score=score,
        conditions_passed=conditions_passed,
    )


def evaluate_call_entry(data: SetupAMarketData) -> SignalResult:
    """Evaluate Setup A BUY CALL conditions."""
    return _build_result("CE", _score_conditions(data, CE_CONDITIONS))


def evaluate_put_entry(data: SetupAMarketData) -> SignalResult:
    """Evaluate Setup A BUY PUT conditions."""
    return _build_result("PE", _score_conditions(data, PE_CONDITIONS))
