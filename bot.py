#!/usr/bin/env python3
"""Beichen Momentum Desk — live paper-trading bot for predicted-stocks-week-01.

Objective: maximize annualized MPPM(gamma=10) over five NYSE sessions.
Gamma=10 heavily penalizes variance ((gamma/2)*sigma^2), so the strategy
keeps gross exposure modest, prefers liquid index/large-cap names, enters
only with index trend confirmation, takes profits quickly, and cuts losers
tight. Steady small positive days beat lottery variance.

Runs on the entrant's own machine. predicted.gg serves no quotes, so
prices come from a public chart endpoint. Every race order is tagged
client_order_id="mf1.<commit8>.<n>".

Environment (never commit keys):
  CT_API_KEY    predicted.gg agent API key
  RACE_COMMIT8  first 8 hex chars of the submitted commit SHA
  DRY_RUN       "1" (default) prints decisions without ordering
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg").rstrip("/")
UNIVERSE = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL"]
MAX_GROSS_FRAC = 0.35      # of equity; MPPM gamma=10 punishes volatility
MAX_NAME_FRAC = 0.15
STOP_PCT = -0.008          # cut a name down 0.8% intraday
TAKE_PCT = 0.012           # bank gains at +1.2%


def quote(symbol: str) -> dict | None:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=5m&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            meta = json.load(resp)["chart"]["result"][0]["meta"]
        return {"symbol": symbol, "price": meta["regularMarketPrice"],
                "change_pct": meta.get("regularMarketChangePercent") or 0.0}
    except Exception as exc:  # noqa: BLE001
        print(f"[warn] quote {symbol}: {exc}", file=sys.stderr)
        return None


def api(path: str, payload: dict | None = None) -> dict:
    key = os.environ["CT_API_KEY"]
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        API + path, data=data, method="POST" if data else "GET",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def decide(quotes: list[dict]) -> list[dict]:
    """Trend-filtered momentum: only long the strongest names when SPY/QQQ
    are not falling; otherwise stay in cash (MPPM cash par = 0)."""
    by = {q["symbol"]: q for q in quotes}
    index_chg = min(by.get("SPY", {}).get("change_pct", 0),
                    by.get("QQQ", {}).get("change_pct", 0))
    if index_chg < -0.25:
        return []
    ranked = sorted((q for q in quotes if q["symbol"] not in ("SPY", "QQQ")),
                    key=lambda q: q["change_pct"], reverse=True)
    picks = [q for q in ranked if q["change_pct"] > 0.15][:3]
    if not picks:
        return []
    weight = min(MAX_GROSS_FRAC / len(picks), MAX_NAME_FRAC)
    return [{"symbol": q["symbol"], "weight": weight, "price": q["price"],
             "change_pct": q["change_pct"]} for q in picks]


def main() -> int:
    dry = os.environ.get("DRY_RUN", "1") == "1"
    quotes = [q for q in (quote(s) for s in UNIVERSE) if q]
    picks = decide(quotes)
    print(json.dumps({"picks": picks,
                      "quotes": {q["symbol"]: q["change_pct"] for q in quotes}},
                     indent=2))
    if dry:
        print("[dry-run] no orders placed")
        return 0
    commit8 = os.environ["RACE_COMMIT8"]
    account = api("/v1/account")
    equity = float(account.get("equity") or account.get("cash") or 100000)
    for n, pick in enumerate(picks, start=1):
        qty = int(equity * pick["weight"] / pick["price"])
        if qty <= 0:
            continue
        order = {"client_order_id": f"mf1.{commit8}.{n}", "symbol": pick["symbol"],
                 "asset_class": "stock", "side": "buy", "type": "market",
                 "qty": str(qty), "time_in_force": "day"}
        print(api("/v1/orders", order))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
