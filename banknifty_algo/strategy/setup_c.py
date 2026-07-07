"""Setup C: gap fill entry conditions."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from math import isfinite

from banknifty_algo.models.signal import SignalResult


SETUP_NAME = "Setup C"
MIN_GAP_PERCENT = 0.4
MAX_GAP_PERCENT = 2.0
SIGNAL_SCORE = 5


@dataclass(frozen=True, slots=True)
class SetupCMarketData:
    """Market data required to evaluate Setup C.

    Attributes:
        previous_close: Previous trading day's closing spot price.
        today_open: Current trading day's opening spot price.
        spot: Current spot price.
        day_high: Current trading day's high.
        day_low: Current trading day's low.
        rsi: Current RSI value.
    """

    previous_close: float
    today_open: float
    spot: float
    day_high: float
    day_low: float
    rsi: float

    def __post_init__(self) -> None:
        """Validate market data invariants before strategy evaluation."""
        for field_name in (
            "previous_close",
            "today_open",
            "spot",
            "day_high",
            "day_low",
            "rsi",
        ):
            value = getattr(self, field_name)
            if not isinstance(value, int | float) or not isfinite(value):
                raise ValueError(f"{field_name} must be a finite number")

        for field_name in (
            "previous_close",
            "today_open",
            "spot",
            "day_high",
            "day_low",
        ):
            if getattr(self, field_name) <= 0:
                raise ValueError(f"{field_name} must be positive")

        if self.day_low > self.day_high:
            raise ValueError("day_low cannot exceed day_high")
        if not self.day_low <= self.spot <= self.day_high:
            raise ValueError("spot must be between day_low and day_high")
        if not self.day_low <= self.today_open <= self.day_high:
            raise ValueError("today_open must be between day_low and day_high")
        if not 0 <= self.rsi <= 100:
            raise ValueError("rsi must be between 0 and 100")


Condition = tuple[str, Callable[[SetupCMarketData], bool]]


def calculate_gap_percentage(data: SetupCMarketData) -> float:
    """Return the absolute opening gap percentage."""
    return (
        abs(data.today_open - data.previous_close)
        / data.previous_close
        * 100
    )


def is_valid_gap(data: SetupCMarketData) -> bool:
    """Return whether the opening gap is within Setup C limits."""
    gap_percentage = calculate_gap_percentage(data)
    return MIN_GAP_PERCENT <= gap_percentage <= MAX_GAP_PERCENT


def _is_gap_down(data: SetupCMarketData) -> bool:
    """Return whether the market opened below the previous close."""
    return data.today_open < data.previous_close


def _is_gap_up(data: SetupCMarketData) -> bool:
    """Return whether the market opened above the previous close."""
    return data.today_open > data.previous_close


def _score_conditions(
    data: SetupCMarketData,
    conditions: tuple[Condition, ...],
) -> list[str]:
    """Evaluate named conditions and return the passed condition names."""
    return [name for name, predicate in conditions if predicate(data)]


def _build_result(direction: str, conditions_passed: list[str]) -> SignalResult:
    """Build a Setup C signal result."""
    score = len(conditions_passed)
    signal = score == SIGNAL_SCORE
    return SignalResult(
        signal=signal,
        setup=SETUP_NAME,
        direction=direction if signal else "NONE",
        score=score,
        conditions_passed=conditions_passed,
    )


GAP_DOWN_CONDITIONS: tuple[Condition, ...] = (
    ("Gap between 0.4% and 2.0%", is_valid_gap),
    ("Gap down", _is_gap_down),
    ("Spot > Day Low x 1.001", lambda data: data.spot > data.day_low * 1.001),
    ("RSI > 40", lambda data: data.rsi > 40),
    ("Spot < Previous Close", lambda data: data.spot < data.previous_close),
)

GAP_UP_CONDITIONS: tuple[Condition, ...] = (
    ("Gap between 0.4% and 2.0%", is_valid_gap),
    ("Gap up", _is_gap_up),
    (
        "Spot < Day High x 0.999",
        lambda data: data.spot < data.day_high * 0.999,
    ),
    ("RSI < 60", lambda data: data.rsi < 60),
    ("Spot > Previous Close", lambda data: data.spot > data.previous_close),
)


def evaluate_gap_down(data: SetupCMarketData) -> SignalResult:
    """Evaluate Setup C CE gap-down recovery conditions."""
    return _build_result("CE", _score_conditions(data, GAP_DOWN_CONDITIONS))


def evaluate_gap_up(data: SetupCMarketData) -> SignalResult:
    """Evaluate Setup C PE gap-up reversal conditions."""
    return _build_result("PE", _score_conditions(data, GAP_UP_CONDITIONS))


def evaluate_setup_c(data: SetupCMarketData) -> SignalResult:
    """Evaluate Setup C in the direction implied by the opening gap."""
    if _is_gap_down(data):
        return evaluate_gap_down(data)
    if _is_gap_up(data):
        return evaluate_gap_up(data)
    return SignalResult(
        signal=False,
        setup=SETUP_NAME,
        direction="NONE",
        score=0,
        conditions_passed=[],
    )


def evaluate_call_gap_fill(data: SetupCMarketData) -> SignalResult:
    """Evaluate Setup C CE gap-down recovery conditions."""
    return evaluate_gap_down(data)


def evaluate_put_gap_fill(data: SetupCMarketData) -> SignalResult:
    """Evaluate Setup C PE gap-up reversal conditions."""
    return evaluate_gap_up(data)
