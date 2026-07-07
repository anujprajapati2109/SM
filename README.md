# BankNifty Options Entry Engine

Production-oriented Python entry-condition engine for a BankNifty options trading system. The project currently implements only the strategy entry layer. Broker connectivity, indicators, filters, execution, and risk controls are intentionally excluded from this milestone.

## Current Architecture

The codebase is split into small strategy modules and shared data models:

- `banknifty_algo.models.candle.Candle` validates OHLCV candle inputs.
- `banknifty_algo.models.signal.SignalResult` standardizes strategy output.
- `banknifty_algo.strategy.setup_a` implements Trend Continuation entries.
- `banknifty_algo.strategy.setup_b` implements Range Breakout entries.
- `banknifty_algo.strategy.setup_c` implements Gap Fill entries.
- `banknifty_algo.tests.test_entry_conditions` verifies entry behavior and edge cases.

## Folder Structure

```text
banknifty_algo/
+-- models/
|   +-- __init__.py
|   +-- candle.py
|   +-- signal.py
+-- strategy/
|   +-- __init__.py
|   +-- setup_a.py
|   +-- setup_b.py
|   +-- setup_c.py
+-- tests/
    +-- __init__.py
    +-- test_entry_conditions.py

test_signal.py
test_bad_signal.py
```

## Completed Modules

- Setup A: Trend Continuation
- Setup B: Range Breakout
- Setup C: Gap Fill
- Shared Candle model
- Shared SignalResult model
- Unit test suite
- Manual signal verification scripts
- Defensive validation for strategy inputs and signal outputs

## How to Run Tests

Run the unit test suite:

```bash
pytest -v
```

Compile the package:

```bash
python -m compileall banknifty_algo
```

Run manual signal checks:

```bash
python test_signal.py
python test_bad_signal.py
```

## Current Stable Milestone

`v0.1-entry-engine-complete`

Verified state:

- Setup A complete.
- Setup B complete.
- Setup C complete.
- Unit tests pass.
- Manual signal tests pass.
- Project compiles without errors.

Git is initialized. Milestone commands to run manually:

```bash
git add .
git commit -m "v0.1-entry-engine-complete"
```

## Current Limitations

- Indicators are not implemented.
- No Zerodha Kite Connect integration.
- No strategy filters.
- No risk management.
- No order execution.
- No paper trading.
- No live trading.
- No historical data loader.
- No multi-timeframe candle builder.

## Next Development Milestone

Phase 2 should implement the data and indicator foundation:

- Indicator Engine
- Historical Data Loader
- Multi-timeframe Data Builder
