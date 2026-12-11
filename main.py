#!/usr/bin/env python3
"""BTC Ledger bot: dip-buy the weakest of ETH/SOL/RAY against BTC, ride with a trailing stop.

Score is final BTC x (1 - worst drawdown), so the bot sits in BTC most of the
time and only risks capital after a sharp 6-hour drop versus BTC, where a
mean-reversion bounce is likeliest. One position at a time, 85% of holdings.
Exits: -2.5% stop, 1.2% trailing stop once up more than 1%, or 44h max hold.
No fixed take-profit: a trailing stop lets a real rally run to the end.
"""
import sys
import json

ASSETS = ["ETH", "SOL", "RAY"]
LOOKBACK = 24          # 6 hours of 15-minute candles
DIP = -0.02            # buy when down at least 2% vs BTC over the lookback
SIZE = 85              # percent of total holdings per entry
STOP = -0.025          # hard stop versus entry fill
TRAIL = 0.012          # trailing stop from the peak close since entry
TRAIL_ARM = 0.01       # trailing stop arms after +1%
MAX_HOLD = 176         # steps (44 hours)
COOLDOWN = 8           # steps to wait after an exit before re-entering
FORCE_STEP = 240       # if nothing ever traded, take a small trade for the bar
FORCE_SIZE = 20


def main():
    hist = {a: [] for a in ASSETS}
    last_close = {}
    cash = 1.0
    qty = {a: 0.0 for a in ASSETS}
    pending = {}       # asset -> (side, pct, equity_at_decision, step)
    step = -1
    seen_this_step = set()
    position = None    # asset currently held (filled)
    entry_price = None
    entry_step = None
    peak = None
    intent = None      # (asset, pct) chosen on the RAY line, bought on its next line
    last_exit_step = -10 ** 9
    ever_traded = False

    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            asset = msg["asset"]
            open_p = float(msg["open"])
            close_p = float(msg["close"])
        except Exception:
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        if asset not in hist:
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        if asset in seen_this_step:
            seen_this_step = set()
            step += 1
        elif not seen_this_step:
            step += 1
        seen_this_step.add(asset)

        # Orders that did not fill at the next candle expire unfilled.
        for a in list(pending):
            if pending[a][3] < step - 1:
                del pending[a]
        if intent is not None and step - intent[2] > 2:
            intent = None
        # A pending order for this asset fills at this candle's open.
        if asset in pending and pending[asset][3] == step - 1:
            side, pct, equity_dec, _ = pending.pop(asset)
            if side == "buy":
                spend = equity_dec * pct / 100.0
                if spend <= cash + 1e-9 and open_p > 0:
                    cash -= spend
                    qty[asset] += spend * 0.997 / open_p
                    position = asset
                    entry_price = open_p
                    entry_step = step
                    peak = close_p
                    ever_traded = True
            else:
                prev_close = last_close.get(asset, close_p)
                amount = min(qty[asset], equity_dec * pct / 100.0 / prev_close) if prev_close > 0 else qty[asset]
                if amount > 0:
                    qty[asset] -= amount
                    cash += amount * open_p * 0.997
                    ever_traded = True
                    if qty[asset] * close_p < 1e-9:
                        position = None
                        entry_price = None
                        peak = None
        hist[asset].append(close_p)
        last_close[asset] = close_p
        equity = cash + sum(qty[a] * last_close.get(a, 0.0) for a in ASSETS)

        action = {"action": "hold"}
        if position == asset and asset not in pending and entry_price:
            peak = max(peak, close_p)
            gain = close_p / entry_price - 1.0
            if (gain <= STOP
                    or (gain > TRAIL_ARM and close_p / peak - 1.0 <= -TRAIL)
                    or step - entry_step >= MAX_HOLD):
                action = {"action": "sell", "pct": 100}
                pending[asset] = ("sell", 100, equity, step)
                last_exit_step = step
        elif position is None and not pending:
            if intent is not None and intent[0] == asset:
                pct = min(intent[1], int(cash / equity * 100)) if equity > 0 else 0
                intent = None
                if pct >= 20:
                    action = {"action": "buy", "pct": pct}
                    pending[asset] = ("buy", pct, equity, step)
            elif asset == "RAY" and step - last_exit_step > COOLDOWN:
                # RAY is the last line of a step: all three closes are known.
                rets = {}
                for a in ASSETS:
                    h = hist[a]
                    if len(h) > LOOKBACK:
                        rets[a] = h[-1] / h[-1 - LOOKBACK] - 1.0
                if len(rets) == len(ASSETS):
                    weakest = min(ASSETS, key=lambda a: rets[a])
                    if rets[weakest] <= DIP:
                        if weakest == "RAY":
                            pct = min(SIZE, int(cash / equity * 100)) if equity > 0 else 0
                            if pct >= 20:
                                action = {"action": "buy", "pct": pct}
                                pending[asset] = ("buy", pct, equity, step)
                        else:
                            intent = (weakest, SIZE, step)
                    elif not ever_traded and step >= FORCE_STEP:
                        intent = ("ETH", FORCE_SIZE, step)
        out.write(json.dumps(action, separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
