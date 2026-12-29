"""Deliberately leaky freqtrade-style strategy for `--static-only` checks.

It lives under `examples/freqtrade/` because freqtrade strategies are parsed
without importing freqtrade rather than executed by the dynamic `examples/*.py`
audit.
"""
from freqtrade.strategy import IStrategy


class LeakyStrategy(IStrategy):
    timeframe = "1h"

    def populate_indicators(self, dataframe, metadata):
        rsi = dataframe["rsi"]
        # Look-ahead: min/max cover the entire dataframe, including future candles.
        dataframe["rsi_n"] = (rsi - rsi.min()) / (rsi.max() - rsi.min())
        # Look-ahead: absolute row index reads the final candle of the sample.
        dataframe["last_close"] = dataframe["close"].iloc[-1]
        return dataframe

    def populate_entry_trend(self, dataframe, metadata):
        dataframe.loc[
            (dataframe["rsi_n"] < 0.2) & (dataframe["close"] < dataframe["last_close"]),
            "enter_long",
        ] = 1
        return dataframe

    def populate_exit_trend(self, dataframe, metadata):
        dataframe.loc[dataframe["rsi_n"] > 0.8, "exit_long"] = 1
        return dataframe
