# Kal plan — Mon 7 Dec 2026 (NSE open)

> Archived: `tomorrow-2026-11-25.md` (Wed 25 Nov plan).
> Next NSE holiday: **Fri 25 Dec 2026** (Christmas).
> **Both-side rule added Thu 3 Dec:** buy CE long, buy PE short — see "Trade rules" below.
> **Window rule changed Tue 8 Dec:** entries **09:45–15:15** on non-expiry days, still
> **09:45–12:30** on expiry days. First-ORB-only unchanged.

---

## Fri 4 Dec — what happened (LIVE day, read this first)

**RBI hiked the repo rate 50 bps to 6% at 10:08** (market expected 25). Index fell, bounced
sharply, then faded all session. This was a headline day — every skip rule we have fired.

| | NIFTY | BANKNIFTY |
|---|---|---|
| OR (09:15–09:30) | 25,567.45 – 25,683.85 | 62,835.40 – 63,318.25 |
| first ORB trigger | **10:20 @ 25,716.75** (bar closed above OR high) | **10:10 @ 63,592.25** |
| day high / low | 25,802.35 / 25,457.15 | 64,374.20 / 62,618.45 |
| verdict | **SKIP** — no follow-through in first 2 bars (10:20 → 25,690, 10:25 → 25,681, both back under the OR high) + headline-driven (RBI 12 min earlier) | **SKIP** — trigger was 2 min after the RBI print, late, indices diverged, and 1 lot was ₹40,661 vs the ₹19,000 max order |

Both skips were correct. **The owner then decided to take one trade anyway** — the first live
order of this pack.

### The live trade (first and only, 1 trade/day used)

```
BUY   NIFTY08DEC2625750CE  65 qty @ 160.40   11:47 IST   cost ₹10,426
GTT stop 137.33 created 11:57  ·  target limit 206.55
12:33  GTT stop TRIGGERED → child SELL REJECTED ("Insufficient Funds",
       needs ₹1,91,987 — Angel priced it as a fresh short, not a close)
12:52  manual MARKET exit @ 133.40
──────────────────────────────────────────────────────────────
LOSS  −27 pts × 65 = −₹1,755   (₹255 OVER the ₹1,500 max loss)
```

**Why it lost — three reasons, in order:**

1. **Headline day (RBI).** The move was driven by the policy print, not breadth. Rule 5 said
   skip. The whole hold (11:47→12:52) was post-RBI drift: spot 25,725 → 25,680 = −45 pts,
   and −45 × delta 0.60 = the −27 premium points exactly. Nothing else moved it.
2. **Late entry.** Trigger was 10:20, entry was 11:47 — **87 minutes late.** The premium had
   already faded off its 207.20 high to 160.40. `entry.py` says it plainly: *"a late entry is
   a different trade."*
3. **Execution bug (the extra ₹255).** The stop was right; the GTT did not execute. A broker-side
   SL order would have filled at 137.33 instead of 133.40.

### Fixes — do these Monday, no exceptions

| # | Fix | Why |
|---|---|---|
| 1 | **Stop = `variety: STOPLOSS` (SL/SL-M) exchange order, NOT GTT.** | GTT is not position-aware: its child SELL was rejected for ₹1.92L margin instead of closing the long. An SL order nets against the position, needs no extra margin, and fills at the trigger. |
| 2 | **Enter at the trigger bar, never 87 min later.** | Late entry = faded premium + wide stop + broken R:R. If the signal is older than ~2 bars, it is a different trade — skip it. |
| 3 | Keep the three skip rules **absolute** (headline, no follow-through, divergence). | All three fired on 4 Dec and all three were right. Overriding them cost ₹1,755. |

### Angel API quirks (all hit live on 4 Dec — keep this table)

| Error | Cause | Fix |
|---|---|---|
| `AB4033 Invalid variety` | `placeOrder` without `variety` | always send **`"variety": "NORMAL"`** |
| `AB9008 Invalid Price` (GTT) | `price: 0` not allowed on GTT | send a real limit price (child order price) |
| `rejected: price in multiples of 5 paise` | limit price 206.54 | round limit prices to **0.05** |
| `no Route matched` (GTT create/cancel) | SDK ships a broken `gtt-service/...` prefix | override to `/rest/secure/angelbroking/gtt/v1/createRule` and `.../cancelRule` |
| `AB1004` (GTT cancel) | cancel needs more than `id` | send **`id` + `symboltoken` + `exchange`** |
| `AG7002 not a registered IP` | Orders/GTT need a static IP | owner registered a static IP in SmartAPI "Add App" on 4 Dec (value kept in local-only notes) |

Also: `trader-budget`/`trader-risk` are US-stock oriented — they size `^NSEI` as a share and
block NSE option symbols. Until they are taught options, **size and check the option ticket by
hand** against `config.json` (cost ≤ 19,000, loss at stop ≤ 1,500, R:R ≥ 2, window, 1/day).

---

## Thu 26 Nov — what happened (read this before you trade)

Both ORB entries triggered and **both stopped out**, in the same shape on both indices:
breakout → straight back inside the opening range.

| | NIFTY | BANKNIFTY |
|---|---|---|
| OR (09:15–09:30) | 25,768.65 – 25,876.00 | 63,473.95 – 63,893.90 |
| entry | 25,906.20 (10:25 bar, 10:30) | 63,913.60 (10:20 bar) |
| day high | 25,974.95 @ 10:55 (+68 pts) | 64,104.75 @ 10:50 (+191 pts) |
| stop = OR midpoint | 25,822.32 — hit **13:35** → **−83.88 pts (−1R)** | 63,683.92 — hit **13:30** → **−229.68 pts (−1R)** |
| low after the stop | 25,771.20 @ 13:55 — **2.5 pts above the OR low** | 63,333.45 @ 14:00 — **broke the OR low** |
| close | 25,884.50 (+0.25%) | 63,535.30 (−0.26%) |

**Why it faded — the part that matters for tomorrow:**

- Both indices topped at **10:50–10:55** and reversed together → index-wide, not stock-specific.
- The reversal sat exactly in the **25,950–26,000 hurdle** the pre-market notes had marked.
  Nifty tagged 25,974.95 and gave the whole move back.
- **11:00–11:20 news flip**: Brent crossed **$95** (Houthi attack on a Saudi refinery), Indian
  bonds tumbled, RBI flagged food-inflation risk ahead of the 4 Dec policy, rupee fell to 92.40.
  That is precisely when the slide started.
- **US shut for Thanksgiving** → no global tailwind, thin tape.
- After Wednesday's +470 pt (+1.85%) recovery, profit booking was already loaded up.
- The US Section-301 proposal (17% on India) kept a lid on it.
- It was **not** expiry day: NIFTY's 24 Nov expiry settled Mon 23 Nov, next is **Tue 1 Dec**.

---

## Rules added Thu 26 Nov (owner's rules — kept in local notes) — follow every session

### 1. The scan runs in the morning — that is the whole point

- Run the scan **before 09:15**, in the pre-open slot (**~08:45–09:10**). Never later, never
  after the open.
- Order: `trader-scanner` (daily scan → `trader/watchlist.json`) → `trader-news` on the hits →
  then and only then arm `trader-entry` on `^NSEI` and `^NSEBANK`.
- **No entry is considered until today's scan and news check are done.**
- Every one of the context points from Thu 26 (the 11:00 oil/RBI flip, the 25,950–26,000 band,
  Nifty vs BankNifty divergence, thin holiday tape in the US) is checked in that same morning
  pass — written down before the bell, not remembered mid-trade.

### 2. News against us = immediate exit, no waiting

- **Any** news against the position — oil spike, RBI/inflation, tariff talk, rupee slide,
  global risk-off, an index-wide reversal — → **exit right then**.
- Do not wait for the stop. Do not wait for a better price. Do not wait for the next bar.
- When it happens, the agent says it directly and plainly: **"Exit now"** + the reason, one line.
- **Automated backstop** (already in `trader/alerts.json`, needs no setup each morning):
  - `nifty-adverse` — rings once a day when `^NSEI` is **0.5% down** from the previous close.
  - `banknifty-adverse` — same for `^NSEBANK`.
  - When either rings: run `/trader-news` on that index and act. `pct` is one number — change
    it in `trader/alerts.json` if 0.5% is too wide or too tight.
- The alert is a backstop, never the rule. The rule is: **you exit on the news itself.**

### 3. Protecting the stop — the main point

The goal is **fewer bad entries**, not a smaller loss on a bad one.

- **A stop is never moved further away, never deleted, never quietly widened.** The target is
  never pulled closer to "make it work". This is the one rule that protects the account, and it
  is absolute.
- Trade only the **first ORB**, only inside the window (**09:45–15:15** on non-expiry
  days; **09:45–12:30** on expiry days — see rule change Tue 8 Dec below). No 2nd, 3rd or lunch
  attempts.
- **Skip the session** when any of these is true:
  - the trigger would land **inside a known resistance band** instead of through it
    (Thu 26 Nov: 25,950–26,000 — Nifty tagged it at 25,974.95 and reversed);
  - NIFTY and BANKNIFTY **diverge** (Thu: Nifty +0.25%, BankNifty −0.26%);
  - the move is being driven by a **headline** (crude, RBI, tariff) rather than by breadth;
  - there is **no follow-through in the first 2 bars** after the break — the fade starts then.
- The honest part: **no rule can promise a stop will never be hit.** Anyone promising that is
  selling something. What we can promise is that the loss is small, known before entry, already
  sized inside `max_loss_per_trade_usd`, and **never moved**. A −1R day is the cost of the trade,
  not a failure.

---

## Account / broker — Angel One SmartAPI connected ✅

- Client code + credentials: **local only** — `trader/state/local-notes.md` and
  `trader/state/angel.env` (both gitignored, never in this repo, never in chat).
  Login needs **password + TOTP**
  (the SDK's TOTP-only route is dead: `loginByPassword` is the working one).
- Credentials: `trader/state/angel.env` — gitignored, never in chat.
  (`ANGEL_CLIENT_CODE`, `ANGEL_API_KEY`, `ANGEL_PASSWORD`, `ANGEL_TOTP_SECRET`;
  `ANGEL_SECRET_KEY` not issued by Angel.)
- Test: `python trader/angel.py whoami` → LOGIN OK + funds. Also `positions`, `orderbook`.
- Order: `python trader/angel.py place --file trader/angel-order.json --live`
  — refuses unless trader-risk PASS today + your recorded yes today (+ the Allow-once card).
- **Cash ₹20,000 confirmed Fri 4 Dec 10:04 IST** (was ₹0 on Tue 24 Nov). Matches `budget: 20000`.

### Limits (config, already sized for 20k)

budget **20,000** · max order **19,000** · min order 300 · **max loss/trade 1,500** ·
**daily loss 1,500** · **1 trade/day** · max 3 orders/day · entries **09:45–15:15**
(non-expiry days; expiry days **09:45–12:30**) ·
flat **15:15** · `paper: true` (Angel has no paper → a real order needs `--live`).

1 lot sizing at these limits (Oct trades used Nifty 65 / BankNifty 30 — re-confirm on the chain):
- Nifty 1 lot ≈ 65 × ₹150–250 premium = **₹10k–16k** → inside the 19,000 cap.
- ₹1,500 max loss ÷ 65 = **₹23** premium stop (Nifty) · ÷ 30 = **₹50** (BankNifty). Raised 4 Dec.

## Market context (last: Thu 26 Nov close)

| | NIFTY | BANKNIFTY |
|---|---|---|
| close | **25,884.50** (+0.25%) | **63,535.30** (−0.26%) |
| day range | 25,733.50 – 25,974.95 | 63,332.30 – 64,104.75 |
| shape | up early, faded from 11:00, bounced into close | same, weaker — closed red |

Watch band: **25,950–26,000** overhead on Nifty (the exact rejection zone), support at the
25,768 OR low and then 25,650. BankNifty overhead 64,000–64,500, support 63,000.

## Expiries

Rule: NSE index expiry = **Tuesday**; if Tuesday is a trading holiday, expiry moves to the
**previous trading day**.

- **NIFTY weekly → next Tue 8 Dec 2026** (the 1 Dec expiry settled Tue 1 Dec — done).
- **BANKNIFTY monthly → 29 Dec 2026** (BankNifty has no weeklies).
- Confirm both on the NSE option chain before buying.

## Trade rules (index options — BOTH sides, first ORB; added Thu 3 Dec 2026 by the owner)

**Instrument:** index options only. **Long = buy CE. Short = buy PE.** Buying an option both
ways is allowed — no naked selling, no writing, no futures, no spreads. Long-only is retired.

### Shared (both sides)
1. Opening range = **9:15–9:30** (three 5-min bars).
2. **First** signal bar only, and only after **09:45**. No 2nd, 3rd or lunch attempts.
3. Stop + target set **before** the buy. **Stop = an exchange `variety: STOPLOSS` order
   (SL/SL-M), never a GTT** — GTT's child order gets rejected for margin and leaves you
   unprotected (happened Fri 4 Dec, cost ₹255 extra). Target = **2R**, as a limit order with a
   price rounded to a multiple of 0.05. Flat **15:15**.
   **1 trade/day** (one side only — if the long fired, no short the same day, and vice versa).
3b. **Enter on the trigger bar or the one right after it.** If the signal is more than ~2 bars
   old, it is a different trade — the premium has faded and the stop is wider. Skip it.
4. **The stop is never moved further away, never deleted, never widened.** Absolute.
5. Skip the session when: the signal lands **inside a known resistance/support band** instead of
   through it · the two indices **diverge** · the move is **headline-driven** (crude, RBI, tariff,
   FX) rather than breadth · **no follow-through in the first 2 bars**.
6. **News against the position = exit now**, don't wait for the stop. Say the reason out loud.
7. Entry window **09:45–15:15** on non-expiry days, **09:45–12:30** on expiry days
   (NIFTY weekly expiry day + monthly expiry days). Flat **15:15**, no exceptions, no overnight.
   **Rule change Tue 8 Dec (owner):** the 12:30 cutoff used to be every day; it now applies
   only on expiry days. First-ORB-only and "enter on the trigger bar or the one right after"
   are unchanged — a late first signal is still a late trade, window or not.

### LONG — buy CE
- Trigger: a 5-min bar **CLOSES above the OR high** after 09:45.
- Stop = OR midpoint (below entry) · Target = 2R up.
- BankNifty longs only **above 62,000**.
- Max-pain check: no CE if max pain sits **100+ below** spot.

### SHORT — buy PE
- Trigger: a 5-min bar **CLOSES below the OR low** after 09:45.
- Stop = OR midpoint (above entry) · Target = 2R down.
- BankNifty shorts only **below 64,000** (mirror of the long level). ← confirm
- Max-pain check: no PE if max pain sits **100+ above** spot.
- Prefer a **fresh breakdown**, not a chase: if the break happened before 09:45 or the index is
  already 100+ pts / RSI < 30 past the OR low, it is late — skip or wait for the next signal.
- **Event guard:** no fresh entry in the last hour before a scheduled RBI/Fed decision day if the
  move is headline-driven (RBI policy = Fri 4 Dec 2026).

### Expiry for the contract
- **NIFTY weekly → next Tuesday** (8 Dec 2026; the 1 Dec expiry settled Tue 1 Dec).
- **BANKNIFTY monthly → 29 Dec 2026** (no weeklies). Confirm on the chain before buying.

## Schedule (all IST)

| ~08:45 | `python trader/angel.py whoami` → must show **₹20,000** cash |
| ~08:45 | **the morning scan**: `trader-scanner` → `trader-news` → then arm `trader-entry` |
| ~09:00 | overnight news: US close, GIFT Nifty, crude, USDINR |
| 09:15 | NSE opens → `entry.py check ^NSEI` + `entry.py check ^NSEBANK` |
| 09:15 | refresh NSE cookies (`premium_watch.py` needs them) |
| 09:45–15:15 | entry window (**expiry days: closes 12:30**) |
| on trigger | size by hand (config limits) → `/trader-risk` on the ticket → **your yes** → `placeOrder` with `variety: NORMAL` → **immediately** place `variety: STOPLOSS` exit order + 2R limit target (0.05-rounded) → verify both in the order book |
| 12:30 | **entry window closes on expiry days** — non-expiry days it runs to 15:15 |
| any time | adverse news → **exit now**, say the reason out loud |
| 15:15 | flat, no exceptions |

## Open decisions — answer before 09:15

1. **₹20,000 in Angel?** (it showed ₹0 on Tue 24 Nov)
2. ~~Max loss ₹800 → raise to ₹1,500?~~ **DONE Fri 4 Dec: 1,500 / 1,500** (was ₹12 stop on a Nifty lot, very tight)
3. **BankNifty level 62,000** ok?
4. ~~`paper: true` stays until the first order~~ **FIRST LIVE ORDER PLACED Fri 4 Dec.**
   `config.json` still says `paper: true` but every Angel order is real — the flag is now
   misleading. **Decide: flip it to `false`** so the recorded state matches reality.
5. **`pct` for the adverse alerts** — 0.5% down, or tighter?

## Safety (never skip)

Three gates for every order: trader-risk **PASS** for that exact order today → your explicit
**"yes"** in chat for that one order → the **Allow once** card. No background/scheduled orders.
Keys stay in `trader/state/angel.env`; never in chat, never in git.
