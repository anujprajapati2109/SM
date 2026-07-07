"""Tests for BankNifty entry condition setups."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from banknifty_algo.models.candle import Candle
from banknifty_algo.models.signal import SignalResult
from banknifty_algo.strategy.setup_a import (
    SetupAMarketData,
    evaluate_call_entry,
    evaluate_put_entry,
)
from banknifty_algo.strategy.setup_b import (
    SetupBMarketData,
    evaluate_call_breakout,
    evaluate_put_breakout,
)
from banknifty_algo.strategy.setup_c import (
    SetupCMarketData,
    calculate_gap_percentage,
    evaluate_gap_down,
    evaluate_gap_up,
    evaluate_call_gap_fill,
    evaluate_setup_c,
)


def _valid_setup_a_ce_data(**overrides: float | str) -> SetupAMarketData:
    data = {
        "ema20_1h": 46200.0,
        "ema50_1h": 46000.0,
        "ema20_15m": 46300.0,
        "ema50_15m": 46100.0,
        "spot": 46400.0,
        "vwap": 46350.0,
        "supertrend_direction": 1,
        "pcr": 1.25,
        "rsi": 62.0,
        "candle_15m": Candle(
            open=46300.0,
            high=46420.0,
            low=46210.0,
            close=46400.0,
            volume=250000.0,
        ),
        "candle_5m": Candle(
            open=46380.0,
            high=46450.0,
            low=46360.0,
            close=46420.0,
            volume=125000.0,
        ),
        "previous_5m": Candle(
            open=46350.0,
            high=46400.0,
            low=46340.0,
            close=46380.0,
            volume=100000.0,
        ),
        "average_10_candle_volume": 100000.0,
    }
    data.update(overrides)
    return SetupAMarketData(**data)


def _valid_setup_a_pe_data(**overrides: float | str) -> SetupAMarketData:
    data = {
        "ema20_1h": 46000.0,
        "ema50_1h": 46200.0,
        "ema20_15m": 45900.0,
        "ema50_15m": 46100.0,
        "spot": 45800.0,
        "vwap": 45880.0,
        "supertrend_direction": -1,
        "pcr": 0.75,
        "rsi": 38.0,
        "candle_15m": Candle(
            open=45920.0,
            high=45980.0,
            low=45780.0,
            close=45800.0,
            volume=250000.0,
        ),
        "candle_5m": Candle(
            open=45810.0,
            high=45820.0,
            low=45750.0,
            close=45770.0,
            volume=125000.0,
        ),
        "previous_5m": Candle(
            open=45820.0,
            high=45840.0,
            low=45780.0,
            close=45810.0,
            volume=100000.0,
        ),
        "average_10_candle_volume": 100000.0,
    }
    data.update(overrides)
    return SetupAMarketData(**data)


def _range_candles() -> list[Candle]:
    return [
        Candle(45900.0, 46000.0, 45820.0, 45920.0, 100000.0),
        Candle(45920.0, 46030.0, 45840.0, 45940.0, 98000.0),
        Candle(45940.0, 46100.0, 45900.0, 46040.0, 99000.0),
        Candle(46040.0, 46120.0, 45920.0, 46060.0, 102000.0),
        Candle(46060.0, 46090.0, 45890.0, 46000.0, 97000.0),
        Candle(46000.0, 46150.0, 45960.0, 46100.0, 101000.0),
        Candle(46100.0, 46180.0, 45980.0, 46080.0, 103000.0),
        Candle(46080.0, 46200.0, 46000.0, 46150.0, 96000.0),
        Candle(46150.0, 46160.0, 45970.0, 46080.0, 104000.0),
    ]


def _ce_breakout_candle() -> Candle:
    return Candle(46180.0, 46260.0, 46160.0, 46225.0, 160000.0)


def _pe_breakout_candle() -> Candle:
    return Candle(45820.0, 45840.0, 45740.0, 45770.0, 160000.0)


def _valid_setup_c_ce_data(**overrides: float) -> SetupCMarketData:
    data = {
        "previous_close": 46000.0,
        "today_open": 45700.0,
        "spot": 45850.0,
        "day_low": 45700.0,
        "day_high": 45920.0,
        "rsi": 48.0,
    }
    data.update(overrides)
    return SetupCMarketData(**data)


def _valid_setup_c_pe_data(**overrides: float) -> SetupCMarketData:
    data = {
        "previous_close": 46000.0,
        "today_open": 46300.0,
        "spot": 46150.0,
        "day_low": 46080.0,
        "day_high": 46300.0,
        "rsi": 54.0,
    }
    data.update(overrides)
    return SetupCMarketData(**data)


def test_valid_ce_setup_a() -> None:
    result = evaluate_call_entry(_valid_setup_a_ce_data())

    assert result.signal is True
    assert result.setup == "Setup A"
    assert result.direction == "CE"
    assert result.score == 9


def test_valid_pe_setup_a() -> None:
    result = evaluate_put_entry(_valid_setup_a_pe_data())

    assert result.signal is True
    assert result.setup == "Setup A"
    assert result.direction == "PE"
    assert result.score == 9


def test_invalid_setup_a() -> None:
    result = evaluate_call_entry(
        _valid_setup_a_ce_data(
            ema20_1h=45900.0,
            spot=46300.0,
            supertrend_direction=-1,
            pcr=1.0,
            rsi=72.0,
        )
    )

    assert result.signal is False
    assert result.direction == "NONE"
    assert result.score == 4


def test_valid_setup_b_call_breakout() -> None:
    result = evaluate_call_breakout(
        SetupBMarketData(
            completed_5m_candles=[*_range_candles(), _ce_breakout_candle()],
            spot=46230.0,
            vwap=46100.0,
            average_volume=100000.0,
        )
    )

    assert result.signal is True
    assert result.setup == "Setup B"
    assert result.direction == "CE"
    assert result.score == 5
    assert result.stop_loss == 45790.0


def test_valid_setup_b_put_breakout() -> None:
    result = evaluate_put_breakout(
        SetupBMarketData(
            completed_5m_candles=[*_range_candles(), _pe_breakout_candle()],
            spot=45780.0,
            vwap=45900.0,
            average_volume=100000.0,
        )
    )

    assert result.signal is True
    assert result.setup == "Setup B"
    assert result.direction == "PE"
    assert result.score == 5
    assert result.stop_loss == 46230.0


def test_setup_b_uses_latest_nine_completed_candles() -> None:
    stale_candle = Candle(
        open=44000.0,
        high=47000.0,
        low=43000.0,
        close=45000.0,
        volume=90000.0,
    )
    result = evaluate_call_breakout(
        SetupBMarketData(
            completed_5m_candles=[
                stale_candle,
                *_range_candles(),
                _ce_breakout_candle(),
            ],
            spot=46230.0,
            vwap=46100.0,
            average_volume=100000.0,
        )
    )

    assert result.signal is True
    assert result.score == 5


def test_setup_b_rejects_fewer_than_ten_completed_candles() -> None:
    with pytest.raises(ValueError, match="at least 10 candles"):
        SetupBMarketData(
            completed_5m_candles=_range_candles(),
            spot=46230.0,
            vwap=46100.0,
            average_volume=100000.0,
        )


def test_setup_b_invalid_when_range_width_too_small() -> None:
    tight_range = [
        Candle(46000.0, 46050.0, 45950.0, 46010.0, 100000.0)
        for _ in range(9)
    ]
    result = evaluate_call_breakout(
        SetupBMarketData(
            completed_5m_candles=[*tight_range, _ce_breakout_candle()],
            spot=46230.0,
            vwap=46100.0,
            average_volume=100000.0,
        )
    )

    assert result.signal is False
    assert result.direction == "NONE"
    assert result.stop_loss is None
    assert "Range width between 150 and 600 points" not in (
        result.conditions_passed
    )


def test_setup_b_invalid_when_range_width_too_large() -> None:
    wide_range = [
        Candle(46000.0, 46500.0, 45700.0, 46010.0, 100000.0)
        for _ in range(9)
    ]
    result = evaluate_call_breakout(
        SetupBMarketData(
            completed_5m_candles=[*wide_range, _ce_breakout_candle()],
            spot=46600.0,
            vwap=46100.0,
            average_volume=100000.0,
        )
    )

    assert result.signal is False
    assert result.direction == "NONE"
    assert result.stop_loss is None
    assert "Range width between 150 and 600 points" not in (
        result.conditions_passed
    )


def test_setup_b_invalid_when_single_candle_exceeds_70_percent_range() -> None:
    candles = _range_candles()
    candles[0] = Candle(45900.0, 46100.0, 45820.0, 45920.0, 100000.0)
    result = evaluate_call_breakout(
        SetupBMarketData(
            completed_5m_candles=[*candles, _ce_breakout_candle()],
            spot=46230.0,
            vwap=46100.0,
            average_volume=100000.0,
        )
    )

    assert result.signal is False
    assert result.direction == "NONE"
    assert result.stop_loss is None
    assert "No candle larger than 70% of total range" not in (
        result.conditions_passed
    )


@pytest.mark.parametrize(
    ("breakout_candle", "spot", "average_volume", "missing_condition"),
    [
        (
            Candle(46180.0, 46220.0, 46160.0, 46220.0, 160000.0),
            46230.0,
            100000.0,
            "Latest close > range_high + 20",
        ),
        (
            _ce_breakout_candle(),
            46090.0,
            100000.0,
            "Spot > VWAP",
        ),
        (
            Candle(46180.0, 46260.0, 46160.0, 46225.0, 150000.0),
            46230.0,
            100000.0,
            "Latest volume > 1.5x average",
        ),
    ],
)
def test_setup_b_call_breakout_requires_all_breakout_conditions(
    breakout_candle: Candle,
    spot: float,
    average_volume: float,
    missing_condition: str,
) -> None:
    result = evaluate_call_breakout(
        SetupBMarketData(
            completed_5m_candles=[*_range_candles(), breakout_candle],
            spot=spot,
            vwap=46100.0,
            average_volume=average_volume,
        )
    )

    assert result.signal is False
    assert result.direction == "NONE"
    assert result.stop_loss is None
    assert missing_condition not in result.conditions_passed


def test_valid_setup_c_call_gap_fill() -> None:
    result = evaluate_call_gap_fill(_valid_setup_c_ce_data())

    assert result.signal is True
    assert result.setup == "Setup C"
    assert result.direction == "CE"
    assert result.score == 5


def test_valid_setup_c_put_gap_fill() -> None:
    result = evaluate_gap_up(_valid_setup_c_pe_data())

    assert result.signal is True
    assert result.setup == "Setup C"
    assert result.direction == "PE"
    assert result.score == 5


def test_setup_c_calculates_gap_percentage() -> None:
    data = _valid_setup_c_ce_data()

    assert calculate_gap_percentage(data) == pytest.approx(0.652173913)


@pytest.mark.parametrize(
    "data",
    [
        _valid_setup_c_ce_data(today_open=45820.0, spot=45850.0),
        _valid_setup_c_pe_data(today_open=46180.0, spot=46150.0),
    ],
)
def test_setup_c_gap_too_small(data: SetupCMarketData) -> None:
    result = evaluate_setup_c(data)

    assert result.signal is False
    assert result.direction == "NONE"
    assert "Gap between 0.4% and 2.0%" not in result.conditions_passed


@pytest.mark.parametrize(
    "data",
    [
        _valid_setup_c_ce_data(today_open=45000.0, spot=45850.0, day_low=45000.0),
        _valid_setup_c_pe_data(today_open=47000.0, spot=46150.0, day_high=47000.0),
    ],
)
def test_setup_c_gap_too_large(data: SetupCMarketData) -> None:
    result = evaluate_setup_c(data)

    assert result.signal is False
    assert result.direction == "NONE"
    assert "Gap between 0.4% and 2.0%" not in result.conditions_passed


@pytest.mark.parametrize(
    ("data", "evaluator", "missing_condition"),
    [
        (_valid_setup_c_ce_data(rsi=40.0), evaluate_gap_down, "RSI > 40"),
        (_valid_setup_c_pe_data(rsi=60.0), evaluate_gap_up, "RSI < 60"),
    ],
)
def test_setup_c_rsi_failures(
    data: SetupCMarketData,
    evaluator: Callable[[SetupCMarketData], SignalResult],
    missing_condition: str,
) -> None:
    result = evaluator(data)

    assert result.signal is False
    assert result.direction == "NONE"
    assert missing_condition not in result.conditions_passed


@pytest.mark.parametrize(
    ("data", "evaluator", "missing_condition"),
    [
        (
            _valid_setup_c_ce_data(spot=45745.0),
            evaluate_gap_down,
            "Spot > Day Low x 1.001",
        ),
        (
            _valid_setup_c_ce_data(spot=46000.0, day_high=46000.0),
            evaluate_gap_down,
            "Spot < Previous Close",
        ),
        (
            _valid_setup_c_pe_data(spot=46254.0),
            evaluate_gap_up,
            "Spot < Day High x 0.999",
        ),
        (
            _valid_setup_c_pe_data(spot=46000.0, day_low=46000.0),
            evaluate_gap_up,
            "Spot > Previous Close",
        ),
    ],
)
def test_setup_c_spot_condition_failures(
    data: SetupCMarketData,
    evaluator: Callable[[SetupCMarketData], SignalResult],
    missing_condition: str,
) -> None:
    result = evaluator(data)

    assert result.signal is False
    assert result.direction == "NONE"
    assert missing_condition not in result.conditions_passed


@pytest.mark.parametrize(
    "data",
    [
        _valid_setup_c_ce_data(
            today_open=45816.0,
            day_low=45816.0,
            spot=45870.0,
        ),
        _valid_setup_c_pe_data(
            today_open=46184.0,
            day_high=46250.0,
            spot=46120.0,
        ),
    ],
)
def test_setup_c_accepts_0_4_percent_gap_boundary(
    data: SetupCMarketData,
) -> None:
    result = evaluate_setup_c(data)

    assert calculate_gap_percentage(data) == pytest.approx(0.4)
    assert result.signal is True


@pytest.mark.parametrize(
    "data",
    [
        _valid_setup_c_ce_data(
            today_open=45080.0,
            day_low=45080.0,
            spot=45850.0,
        ),
        _valid_setup_c_pe_data(
            today_open=46920.0,
            day_high=46920.0,
            spot=46150.0,
        ),
    ],
)
def test_setup_c_accepts_2_0_percent_gap_boundary(
    data: SetupCMarketData,
) -> None:
    result = evaluate_setup_c(data)

    assert calculate_gap_percentage(data) == pytest.approx(2.0)
    assert result.signal is True


@pytest.mark.parametrize(
    ("data", "expected_signal", "expected_score"),
    [
        (
            _valid_setup_a_ce_data(
                spot=46340.0,
                supertrend_direction=-1,
                pcr=1.1,
            ),
            False,
            6,
        ),
        (
            _valid_setup_a_ce_data(spot=46340.0, pcr=1.1),
            True,
            7,
        ),
    ],
)
def test_setup_a_score_edges(
    data: SetupAMarketData,
    expected_signal: bool,
    expected_score: int,
) -> None:
    result = evaluate_call_entry(data)

    assert result.signal is expected_signal
    assert result.score == expected_score
