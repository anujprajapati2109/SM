"""Setup B: range breakout entry conditions."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

from banknifty_algo.models.candle import Candle
from banknifty_algo.models.signal import SignalResult


SETUP_NAME = "Setup B"
CONSOLIDATION_CANDLES = 9
MIN_COMPLETED_CANDLES = CONSOLIDATION_CANDLES + 1
MIN_RANGE_WIDTH = 150.0
MAX_RANGE_WIDTH = 600.0
MAX_CANDLE_RANGE_FRACTION = 0.70
BREAKOUT_BUFFER = 20.0
VOLUME_MULTIPLIER = 1.5
STOP_LOSS_BUFFER = 30.0


@dataclass(frozen=True, slots=True)
class SetupBMarketData:
    """Market data required to evaluate Setup B."""

    completed_5m_candles: Sequence[Candle]
    spot: float
    vwap: float
    average_volume: float

    def __post_init__(self) -> None:
        """Validate data before strategy evaluation."""
        if len(self.completed_5m_candles) < MIN_COMPLETED_CANDLES:
            raise ValueError(
                "completed_5m_candles must contain at least "
                f"{MIN_COMPLETED_CANDLES} candles"
            )
        if not all(
            isinstance(candle, Candle) for candle in self.completed_5m_candles
        ):
            raise TypeError("completed_5m_candles must contain Candle objects")
        for field_name in ("spot", "vwap", "average_volume"):
            value = getattr(self, field_name)
            if not isinstance(value, int | float) or not isfinite(value):
                raise ValueError(f"{field_name} must be a finite number")
            if value <= 0:
                raise ValueError(f"{field_name} must be positive")


def _range_bounds(candles: Sequence[Candle]) -> tuple[float, float]:
    """Return the high and low of the completed candle range."""
    return max(candle.high for candle in candles), min(
        candle.low for candle in candles
    )


def _latest_completed_window(candles: Sequence[Candle]) -> Sequence[Candle]:
    """Return the latest candles used by Setup B.

    The final candle in this window is the breakout candle. The preceding
    nine candles form the consolidation range.
    """
    if len(candles) < MIN_COMPLETED_CANDLES:
        raise ValueError(
            f"at least {MIN_COMPLETED_CANDLES} completed candles are required"
        )
    return candles[-MIN_COMPLETED_CANDLES:]


def _consolidation_candles(candles: Sequence[Candle]) -> Sequence[Candle]:
    """Return the nine completed candles used for range calculation."""
    return _latest_completed_window(candles)[:-1]


def _breakout_candle(candles: Sequence[Candle]) -> Candle:
    """Return the latest completed breakout candle."""
    return _latest_completed_window(candles)[-1]


def _range_metrics(candles: Sequence[Candle]) -> tuple[float, float, float]:
    """Return range high, range low, and range width."""
    range_high, range_low = _range_bounds(candles)
    return range_high, range_low, range_high - range_low


def _range_conditions(data: SetupBMarketData) -> list[str]:
    """Evaluate common Setup B range conditions."""
    range_candles = _consolidation_candles(data.completed_5m_candles)
    _, _, range_width = _range_metrics(range_candles)
    conditions_passed: list[str] = []

    if MIN_RANGE_WIDTH <= range_width <= MAX_RANGE_WIDTH:
        conditions_passed.append("Range width between 150 and 600 points")

    if range_width > 0 and all(
        candle.high - candle.low
        <= MAX_CANDLE_RANGE_FRACTION * range_width
        for candle in range_candles
    ):
        conditions_passed.append(
            "No candle larger than 70% of total range"
        )

    return conditions_passed


def _build_result(direction: str, conditions_passed: list[str]) -> SignalResult:
    """Build a Setup B signal result."""
    score = len(conditions_passed)
    signal = score == 5
    return SignalResult(
        signal=signal,
        setup=SETUP_NAME,
        direction=direction if signal else "NONE",
        score=score,
        stop_loss=None,
        conditions_passed=conditions_passed,
    )


def _build_breakout_result(
    direction: str,
    conditions_passed: list[str],
    stop_loss: float,
) -> SignalResult:
    """Build a Setup B result with stop loss only for valid breakouts."""
    score = len(conditions_passed)
    signal = score == 5
    return SignalResult(
        signal=signal,
        setup=SETUP_NAME,
        direction=direction if signal else "NONE",
        score=score,
        stop_loss=stop_loss if signal else None,
        conditions_passed=conditions_passed,
    )


def evaluate_call_breakout(data: SetupBMarketData) -> SignalResult:
    """Evaluate Setup B CE breakout conditions."""
    range_high, range_low, _ = _range_metrics(
        _consolidation_candles(data.completed_5m_candles)
    )
    latest_candle = _breakout_candle(data.completed_5m_candles)
    conditions_passed = _range_conditions(data)

    if latest_candle.close > range_high + BREAKOUT_BUFFER:
        conditions_passed.append("Latest close > range_high + 20")
    if data.spot > data.vwap:
        conditions_passed.append("Spot > VWAP")
    if latest_candle.volume > VOLUME_MULTIPLIER * data.average_volume:
        conditions_passed.append("Latest volume > 1.5x average")

    return _build_breakout_result(
        direction="CE",
        conditions_passed=conditions_passed,
        stop_loss=range_low - STOP_LOSS_BUFFER,
    )


def evaluate_put_breakout(data: SetupBMarketData) -> SignalResult:
    """Evaluate Setup B PE breakout conditions."""
    range_high, range_low, _ = _range_metrics(
        _consolidation_candles(data.completed_5m_candles)
    )
    latest_candle = _breakout_candle(data.completed_5m_candles)
    conditions_passed = _range_conditions(data)

    if latest_candle.close < range_low - BREAKOUT_BUFFER:
        conditions_passed.append("Latest close < range_low - 20")
    if data.spot < data.vwap:
        conditions_passed.append("Spot < VWAP")
    if latest_candle.volume > VOLUME_MULTIPLIER * data.average_volume:
        conditions_passed.append("Latest volume > 1.5x average")

    return _build_breakout_result(
        direction="PE",
        conditions_passed=conditions_passed,
        stop_loss=range_high + STOP_LOSS_BUFFER,
    )
