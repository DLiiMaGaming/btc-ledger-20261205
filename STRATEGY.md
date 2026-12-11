# Strategy

The score is final BTC multiplied by one minus the worst drawdown, so giving
back gains is punished twice. The bot therefore sits in BTC most of the time
and only takes risk after a sharp drop.

- Every step, on the last line of the step (RAY), it compares each asset's
  BTC-quoted close with its close 24 candles (6 hours) earlier.
- If the weakest of ETH, SOL and RAY is down at least 2% versus BTC over that
  window, it buys that asset with 85% of total holdings (fills at the next
  candle's open). A sharp relative drop is where a mean-reversion bounce
  against BTC is most likely, and buying the weakest asset concentrates on
  the deepest dislocation instead of spreading across all three.
- One position at a time. It tracks its own fills, cash and position size
  internally, since the protocol sends no balance feedback.
- Exits, checked on the held asset's line:
  - hard stop at -2.5% versus the entry fill, so a falling knife is cut
    before the drawdown term compounds the loss;
  - a 1.2% trailing stop from the peak close since entry, armed once the
    trade is up more than 1% — there is no fixed take-profit, so a genuine
    rally is ridden instead of sold early, while the trailing stop locks in
    most of the gain when it rolls over;
  - a 44-hour maximum hold, so capital is not parked in a dead trade.
- After an exit it waits 8 steps before re-entering, so it does not
  immediately re-buy the same falling asset.
- If nothing has traded by step 240, it buys 20% ETH so the entry clears
  the one-filled-trade bar.

On the practice window this scored about 1.089 in local simulation
(final BTC about 1.09, worst drawdown about 2.8%, 7 trades), with both
chronological halves of the window net positive (about 1.013 and 1.065).
