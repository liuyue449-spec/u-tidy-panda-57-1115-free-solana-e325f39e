"""Hourly Solana bars bot (v2): slow cross-sectional momentum with a cash gate.

Each batch is one hourly bar. Every 6 bars the bot ranks the seven symbols
by risk-adjusted 48-bar momentum (adaptive when warm-up history is shorter),
penalises symbols trading below their 24-bar mean, and holds the top three
only while their momentum is positive -- otherwise it sits in cash, which
is how it tries to finish above buy-and-hold in a falling tape while still
joining a rising one. Deterministic and offline; paper replay only.
"""
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

TOP_N = 3
REBALANCE_EVERY = 6
TARGET_WEIGHT = 0.24            # just under the 25% per-symbol cap
MIN_TRADE = 2_000_000           # 2 USDC in quote units; min notional is 1
LONG_LOOKBACK = 48
SHORT_LOOKBACK = 12
TREND_WINDOW = 24

closes = {}                     # symbol -> [close, ...] raw scaled ints
fills_seen = 0


def score(symbol):
    """Blended momentum, volatility-adjusted, with a below-trend penalty."""
    series = closes.get(symbol, [])
    if len(series) < 13:
        return None
    long_lb = min(LONG_LOOKBACK, len(series) - 1)
    long_mom = series[-1] / series[-1 - long_lb] - 1.0
    short_mom = series[-1] / series[-1 - SHORT_LOOKBACK] - 1.0
    blended = 0.7 * long_mom + 0.3 * short_mom
    rets = [series[i] / series[i - 1] - 1.0
            for i in range(max(1, len(series) - TREND_WINDOW), len(series))]
    vol = statistics.pstdev(rets) if len(rets) > 2 else 0.01
    ranked = blended / (10.0 * vol + 0.001)
    window = series[-TREND_WINDOW:]
    if series[-1] < sum(window) / len(window):
        ranked -= 2.0           # below its own trend: demand much more proof
    return ranked, blended


def on_batch(state, batch):
    global fills_seen
    for bar in batch["bars"]:
        closes.setdefault(bar["symbol"], []).append(int(bar["c"]))
    fills_seen += sum(1 for f in batch["fills"] if f.get("status") == "filled")
    if state.warming_up:
        return []
    # Rebalance on schedule; late in the window, rebalance once more if the
    # trade count is still short of the guardrail pace.
    traded_bars = state.seq - state.warmup_bars
    due = traded_bars % REBALANCE_EVERY == 0
    if not due and traded_bars >= 54 and fills_seen < 8 and traded_bars % 3 == 0:
        due = True
    if not due:
        return []

    ranked = []
    for symbol in state.symbols:
        got = score(symbol)
        if got is not None and got[1] > 0:      # cash gate: positive momentum only
            ranked.append((got[0], symbol))
    ranked.sort(reverse=True)
    wanted = {symbol for _, symbol in ranked[:TOP_N]}

    orders = []
    for symbol, holding in list(state.positions.items()):
        if symbol not in wanted and holding.qty > 0:
            orders.append({"side": "sell", "symbol": symbol,
                           "qty": holding.qty, "max_slippage_bps": 300})
    for symbol in sorted(wanted):
        target = int(state.equity * TARGET_WEIGHT)
        holding = state.positions.get(symbol)
        held_value = state.value(symbol, holding.qty) if holding else 0
        spend = min(target - held_value, state.weight_room(symbol), state.cash)
        # Small drift top-ups double as the activity that keeps the trade
        # count healthy; below the threshold they are not worth the fee.
        if spend >= max(MIN_TRADE, state.equity // 200):
            orders.append({"side": "buy", "symbol": symbol,
                           "notional_quote_units": spend,
                           "max_slippage_bps": 300})
    return orders[:16]


if __name__ == "__main__":
    makefun_bars.run(on_batch)
