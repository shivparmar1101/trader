# NSE index-options day-trading pack

Long-only **opening-range breakout (ORB)** on NIFTY / BANKNIFTY index options, with a
rule-check pipeline and an Angel One SmartAPI executor.

Everything here is education and tooling, not financial advice. Most day traders lose
money; a scanner hit is a chart that matched a rule, never a recommendation.

## Layout

```
skills/                 the agent skills (copy these to ~/.claude/skills/ to use them)
  trader-scanner        market scan -> trader/watchlist.json
  trader-news           what is moving a ticker
  trader-entry          opening-range watch: waiting / triggered / expired
  trader-exit           stop (OR midpoint) + target (2R) before you enter
  trader-budget         sizes the position inside your limits -> trader/orders.json
  trader-risk           rules check: PASS or BLOCK (never skips)
  trader-broker         tickets, your yes, the three gates
  trader-alerts         stop / target / flat-by rings
  trader-analyst        SEC earnings reader
  trader-timemachine    replay a trade10,000 times
  trader-pelosi         congressional trades
trader/
  config.json           budget, limits, entry window, flat_by, paper flag
  tomorrow.md           the plan for the next session (archive: tomorrow-2026-10-30.md)
  angel.py              Angel One SmartAPI: whoami / positions / orderbook / quote / place / cancel
  premium_watch.py      live NSE option premium (needs NSE_COOKIES in the environment)
  state/angel.env       YOUR credentials - gitignored, never in git, never in chat
  state/risk.json       trader-risk verdicts
  state/broker.json     every yes, order, fill
  watchlist.json        scanner hits
  plan.json             the current trade plan (entry, stop, target)
  orders.json           proposed orders
```

## Set up on a new machine

1. **Python 3.12** and:
   ```
   pip install smartapi-python pyotp logzero websocket-client requests
   ```
2. Clone this repo.
3. Credentials (they are never in git):
   ```
   copy trader\state\angel.env.example trader\state\angel.env
   ```
   Fill `ANGEL_CLIENT_CODE`, `ANGEL_API_KEY`, `ANGEL_PASSWORD`, `ANGEL_TOTP_SECRET` in an
   editor. Get the API key from smartapi.angelone.in -> My Smart API & Apps (eye icon);
   the TOTP secret from "Enable TOTP". Never paste them in chat.
4. Install the skills so the agent can use them:
   ```
   xcopy /E skills\* %USERPROFILE%\.claude\skills\
   ```
5. Check the connection (read only):
   ```
   python trader\angel.py whoami
   ```
   It prints LOGIN OK and your funds. `positions` and `orderbook` are read-only too.

## A session

| time (IST) | what |
| --- | --- |
| ~08:45 | `python trader/angel.py whoami` - funds must cover one lot |
| ~09:00 | overnight news (US close, GIFT Nifty, crude) |
| 09:15 | NSE opens: `entry.py check ^NSEI` and `entry.py check ^NSEBANK` |
| 09:45-12:30 | entry window: first bar to CLOSE above the 9:15-9:30 range high |
| trigger | `trader-exit` -> `trader-budget` -> `trader-risk` -> your yes -> `angel.py place --live` |
| 15:15 | flat, no exceptions |

## Rules (from `trader/tomorrow.md`)

- First ORB only (9:15-9:30 range). No second, third or lunch attempts.
- GTT stop + target at entry: stop = opening-range midpoint, target = 2R. One trade a day.
- Index options only, long only, expiries listed in the plan.
- Max-pain check before a CE: no call if max pain is 100+ below spot.
- **The scan runs in the morning**, before 09:15. No entry is considered until today's
  `trader-scanner` scan and `trader-news` check are done.
- **News against the position = immediate exit.** Do not wait for the stop. Backstop:
  `trader/alerts.json` rings `nifty-adverse` / `banknifty-adverse` once a day at 0.5% down
  from the previous close.
- **Protect the stop by refusing bad entries, never by moving the stop.** A stop is never
  widened, never deleted. No rule can guarantee a stop will not be hit; what is guaranteed is
  that the loss is sized before entry and never made bigger.

## Orders: three gates, every time

1. `trader-risk` **PASS** for that exact order, today.
2. Your explicit **yes** in chat, for that one order (recorded word for word).
3. The **Allow once** card (the order tool is set to "Needs approval").

`angel.py place` enforces 1 and 2 itself and refuses to run while `config.json` says
`"paper": true` unless you pass `--live`. Angel has no paper account: every Angel order is
real money. Nothing is ever placed from a scheduled or background task.

## Config knobs (`trader/config.json`)

| key | meaning |
| --- | --- |
| `budget` | capital for sizing |
| `max_order_usd` | biggest single order |
| `max_loss_per_trade_usd` | stop-loss budget for one trade |
| `max_daily_loss_usd` | day's total risk |
| `max_trades_per_day` | entries per day |
| `no_entries_before` / `no_entries_after` | entry window |
| `flat_by` | be out by this time |
| `paper` | keep `true` until you decide otherwise |

## Data sources

Free Yahoo chart endpoints for the index bars (5-minute, can lag, never tick-by-tick),
Nasdaq Trader symbol directories for the US universe, NSE option-chain endpoints for
premium and max-pain (they need fresh cookies each morning). None of it is real time and
none of it is guaranteed.
