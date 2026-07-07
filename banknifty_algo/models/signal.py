"""Signal result model for BankNifty option entry setups."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import isfinite


VALID_DIRECTIONS = frozenset({"CE", "PE", "NONE"})


@dataclass(frozen=True, slots=True)
class SignalResult:
    """Result returned by a strategy entry setup evaluation.

    Attributes:
        signal: Whether the setup produced a valid entry signal.
        setup: Strategy setup identifier.
        direction: Option direction, either CE, PE, or NONE.
        score: Number of entry conditions that passed.
        stop_loss: Optional stop-loss price for the signal.
        conditions_passed: Human-readable names of passed conditions.
    """

    signal: bool
    setup: str
    direction: str
    score: int
    stop_loss: float | None = None
    conditions_passed: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validate signal result invariants."""
        if not isinstance(self.signal, bool):
            raise TypeError("signal must be a bool")
        if not self.setup.strip():
            raise ValueError("setup must be a non-empty string")
        if self.direction not in VALID_DIRECTIONS:
            raise ValueError(
                f"direction must be one of {sorted(VALID_DIRECTIONS)}"
            )
        if self.score < 0:
            raise ValueError("score must be non-negative")
        if self.stop_loss is not None:
            if not isinstance(self.stop_loss, int | float):
                raise TypeError("stop_loss must be numeric or None")
            if not isfinite(self.stop_loss) or self.stop_loss <= 0:
                raise ValueError("stop_loss must be a positive finite number")
        if len(self.conditions_passed) != self.score:
            raise ValueError(
                "score must match the number of passed conditions"
            )
