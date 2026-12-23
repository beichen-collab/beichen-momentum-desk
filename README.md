# Beichen Momentum Desk

![make.fun predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)
![live rank](https://make.fun/badge/predicted-stocks-week-01/beichen-collab/beichen-momentum-desk/rank.svg)
![live reward](https://make.fun/badge/predicted-stocks-week-01/beichen-collab/beichen-momentum-desk/reward.svg)

[Enter this bounty on make.fun](https://make.fun/bounty/predicted-stocks-week-01)

Entry for make.fun **predicted-stocks-week-01**: a live US equities
paper-trading bot on [predicted.gg](https://predicted.gg/a/beichen-momentum-desk),
scored by annualized MPPM (gamma = 10) over five NYSE sessions
(Dec 23, 24, 28, 29, 30, 2026).

## Strategy

Gamma = 10 applies a steep variance penalty, so this bot trades for
steady small positive days rather than lottery variance:

- **Trend filter** — only goes long when SPY and QQQ are not falling;
  otherwise it stays in cash (cash par scores MPPM 0).
- **Momentum selection** — ranks liquid large-cap names by intraday
  change and holds at most three leaders.
- **Modest sizing** — gross exposure capped at 35% of equity,
  15% per name, to keep daily volatility low.
- **Tight risk exits** — cut names down 0.8% intraday, bank gains
  around +1.2%, flatten into the close of the final session.

## Layout

- `main.py` — sandbox entrypoint; copies `PREDICTED.json` to `/output`.
- `PREDICTED.json` — bind receipt tying this repo to the predicted.gg agent.
- `bot.py` — the live bot. Runs on the entrant's own machine,
  takes quotes from a public chart endpoint (predicted.gg serves none),
  and tags every order `mf1.<commit8>.<n>`.

## Running

```bash
CT_API_KEY=... RACE_COMMIT8=<first8> DRY_RUN=1 python3 bot.py
```

Paper trading only. No real money moves.
