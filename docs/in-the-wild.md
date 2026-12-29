# Static rules on public strategy code

We ran `backtest-leak-auditor --static-only` over four public repositories of trading code and read every finding
by hand. The point was to check precision on code we did not write: a tool that flags every file gets switched off.
Nothing was executed; `--static-only` only parses the files.

| Repository (commit) | Files | Findings before | Findings after this change | Real look-ahead |
|---|---|---|---|---|
| [freqtrade/freqtrade-strategies](https://github.com/freqtrade/freqtrade-strategies/tree/0e5ccccd543c2b1311b6efe829f419237cb5a26f) | 69 | 5 | 5 | 5 (the 4 strategies in its `lookahead_bias/` exercise folder) |
| [iterativv/NostalgiaForInfinity](https://github.com/iterativv/NostalgiaForInfinity/tree/63b0912130a907990a6951590da8816c9276d98d) | 82 | 39 | 1 | 0 |
| [je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading/tree/611b73f2c3f577ac5b28aaa19ac8c43d3236c7a5) | 26 | 8 | 7 | 2 (one file) |
| [paulcpk/freqtrade-strategies-that-work](https://github.com/paulcpk/freqtrade-strategies-that-work/tree/1e154a2f6b9aeecbaacb7db5ed6b866603daee2c) | 5 | 0 | 0 | 0 |

## What was real

- **freqtrade-strategies:** the four strategies the repository itself marks as having look-ahead bias (full-sample
  `min()`/`max()` normalisation and a `MinMaxScaler` fitted on the whole dataframe). No other file is flagged.
- **quant-trading, `Shooting Star backtest.py` lines 58 and 63:** the pattern requires the *next* candle's high and
  close (`shift(-1)`), but the short is entered at the close of the shooting-star candle itself, so the signal uses
  a bar that has not happened yet.

## What was not, and what changed

The false positives fell into a few shapes, each fixed in the rules with tests that keep the real cases flagged:

- **`rolling(5, center=True) ... .shift(2)`** (NostalgiaForInfinity, 26 findings). A centred window of `w` reads
  `(w - 1) // 2` rows ahead, so shifting by at least that much makes it trailing. `centered_window` now checks for a
  literal `.shift(k)` later in the same chain. `.shift(1)` on a window of 5, or a non-literal window, is still flagged.
- **`rolling(22).apply(lambda x: x[:-1].max())`** (NostalgiaForInfinity). Inside a lambda that
  `rolling` / `expanding` / `ewm` / `resample` `.apply()` calls, `x` is one window, so `x.max()` is not a
  full-sample statistic. A lambda under `groupby(...).apply()` is still flagged, because a group can be a whole
  ticker history.
- **Numbers that are only reported:** `print(...)`, `log.info(...)`, `.format(...)`, f-strings, axis limits and
  other plot calls, and the bounds of `pd.date_range(df.date.min(), df.date.max())`. An f-string inside
  `df.query(...)` / `df.eval(...)` filters rows, so it is still flagged.
- **`isinstance(df["sma"].iloc[-1], float)`** in a freqtrade `populate_*` method (NostalgiaForInfinity, 3 findings)
  checks a type, not a value, so `absolute_position` skips the first argument of `isinstance()` / `type()`.

Still flagged and not leaks, all `medium` (they do not fail CI unless you pass `--fail-on warning`):

- a mean and standard deviation computed on a training split that was already cut with `shuffle=False`
  (quant-trading, Monte Carlo backtest), which the static rules cannot tell from a whole-sample statistic;
- a mean across option strikes on one date (quant-trading, VIX calculator), i.e. cross-sectional;
- a NaN share used only to decide whether to log a warning (NostalgiaForInfinity X8).
- `Oil Money NOK.py` in quant-trading does not parse (`syntax_error`), so it was not checked.

## Research notebooks are a different job

We also ran the rules over [stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading/tree/a6b773efc8fd20573393764d477b74537fb3b35d)
(1,690 `.py` and `.ipynb` files). Findings went from 7,989 to 5,751 with this change, still in 828 files, almost all
`full_sample_statistic`. That repository is mostly exploratory analysis and model evaluation, where full-sample
statistics are the normal thing to compute. The rules are written for strategy code that produces signals; on
research notebooks, run them with `--ignore full_sample_statistic`, or point them at the files that build signals.

## Reproduce

```bash
pip install backtest-leak-auditor
git clone https://github.com/iterativv/NostalgiaForInfinity && git -C NostalgiaForInfinity checkout 63b0912
backtest-leak-auditor --static-only --format json --out nfi.json "NostalgiaForInfinity/**/*.py"
```
