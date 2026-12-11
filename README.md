# Dip-and-Ride BTC Ledger Bot

A trading bot for the make.fun BTC Ledger competition: it sits in BTC, buys
the weakest of ETH/SOL/RAY after a sharp 6-hour drop versus BTC, and rides
the bounce with a trailing stop. See STRATEGY.md for how it decides.

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/DLiiMaGaming/btc-ledger-20261205/rank.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/DLiiMaGaming/btc-ledger-20261205/reward.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Run: `python3 main.py` — reads one JSON candle per line on stdin, answers
one JSON decision per line on stdout.
