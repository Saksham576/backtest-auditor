"""Audit fixed exits at 5% below or 10% above the entry close."""
import vectorbt as vbt

close = vbt.YFData.download(["AAPL", "MSFT"]).get("Close")
fast = vbt.MA.run(close, window=10)
slow = vbt.MA.run(close, window=30)
entries = fast.ma_crossed_above(slow)
exits = fast.ma_crossed_below(slow)
portfolio = vbt.Portfolio.from_signals(close, entries, exits, sl_stop=0.05, tp_stop=0.10)
