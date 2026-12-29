"""Clean freqtrade-style strategy that passes `--static-only`.

It lives under `examples/freqtrade/` because freqtrade strategies are parsed
without importing freqtrade rather than executed by the dynamic `examples/*.py`
audit.
"""
from freqtrade.strategy import IStrategy


class CleanStrategy(IStrategy):
    timeframe = "1h"

    def populate_indicators(self, dataframe, metadata):
        rsi = dataframe["rsi"]
        low = rsi.rolling(100).min()
        high = rsi.rolling(100).max()
        dataframe["rsi_n"] = (rsi - low) / (high - low)
        dataframe["prev_close"] = dataframe["close"].shift(1)
        return dataframe

    def populate_entry_trend(self, dataframe, metadata):
        dataframe.loc[
            (dataframe["rsi_n"] < 0.2) & (dataframe["close"] > dataframe["prev_close"]),
            "enter_long",
        ] = 1
        return dataframe

    def populate_exit_trend(self, dataframe, metadata):
        dataframe.loc[dataframe["rsi_n"] > 0.8, "exit_long"] = 1
        return dataframe
