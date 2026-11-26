# Kal plan — Wed 25 Nov 2026 (NSE reopens)

> **Tue 24 Nov 2026 = NSE/BSE holiday**: Prakash Gurpurb Sri Guru Nanak Dev (Guru Nanak Jayanti).
> Next holiday: Fri 25 Dec 2026 (Christmas).

## Account / broker — Angel One SmartAPI connected ✅

- Connected Tue 24 Nov: client **[REDACTED]**. Login needs **password + TOTP**
  (the SDK's TOTP-only route is dead: `loginByPassword` is the working one).
- Credentials: `trader/state/angel.env` — gitignored, never in chat.
  (`ANGEL_CLIENT_CODE`, `ANGEL_API_KEY`, `ANGEL_PASSWORD`, `ANGEL_TOTP_SECRET`; `ANGEL_SECRET_KEY` not issued by Angel.)
- Test: `python trader/angel.py whoami` → LOGIN OK + funds. Also `positions`, `orderbook`.
- Order: `python trader/angel.py place --file trader/angel-order.json --live`
  — refuses unless trader-risk PASS today + your recorded yes today (+ the Allow-once card).
- **Cash ₹0 right now → ADD ₹20,000 before 09:15.**

### Limits (config, already sized for 20k)
budget **20,000** · max order **19,000** · min order 300 · **max loss/trade 800** ·
**daily loss 800** · **1 trade/day** · max 3 orders/day · entries **09:45–12:30** ·
flat **15:15** · `paper: true` (Angel has no paper → a real order needs `--live`).

1 lot sizing at these limits (Oct trades used Nifty 65 / BankNifty 30 — re-confirm on the chain):
- Nifty 1 lot ≈ 65 × ₹150–250 premium = **₹10k–16k** → inside the 19,000 cap.
- ₹800 max loss ÷ 65 = **₹12** premium stop (Nifty) · ÷ 30 = **₹27** (BankNifty) → tight. **Raise?**

## Market context (last bar: Mon 23 Nov close; Tue was a holiday)

| | NIFTY | BANKNIFTY |
|---|---|---|
| close | **25,349.65** (−1.75%) | **62,585.35** (−3.17%) |
| 20-day | **+12.17%** | **+15.29%** |
| vs MA20 | +4.42% | +7.31% |
| vs 20d high | −1.78% (high 25,808.80) | −3.24% (high 64,680.80) |
| RSI14 | 66.9 | 67.7 |
| ATR14 | 372 pts | 1,231 pts |

Trend up over 20 days, then **one sharp red session** on 23 Nov on above-average volume →
pullback in progress. Both indices still above the 20-day average.

## Expiries (old plan said "Nifty 3-Nov / BankNifty 23-Nov" — both expired)

Rule: NSE index expiry = **Tuesday**; if Tuesday is a trading holiday, expiry moves to the
**previous trading day**.

- **NIFTY weekly → Tue 1 Dec 2026** (the 24 Nov expiry closed on Mon 23 Nov).
- **BANKNIFTY monthly → 29 Dec 2026** (the 23 Nov monthly closed on Mon 23 Nov; BankNifty has no weeklies).
- Confirm both on the NSE option chain before buying.

## Trade rules (unchanged shape: index options, LONG only, first ORB)

1. Opening range = **9:15–9:30** (three 5-min bars). The **first** bar that CLOSES above the
   range high after 09:45 is the entry. No 2nd, 3rd or lunch attempts.
2. GTT stop + target placed at entry: stop = OR midpoint, target = 2R. Flat 15:15. **1 trade/day.**
3. BankNifty longs only above **62,000** (the old 54,000 was stale; spot 62,585). ← confirm this level
4. Max-pain check: no CE if max pain sits 100+ below spot (needs fresh NSE cookies).
5. Expiries: see above.

## Schedule (all IST)

| ~08:45 | `python trader/angel.py whoami` → must show **₹20,000** cash |
| ~09:00 | overnight news: US close, GIFT Nifty, crude, USDINR |
| 09:15 | NSE opens → arm the ORB: `entry.py check ^NSEI` + `entry.py check ^NSEBANK` |
| 09:15 | refresh NSE cookies (`premium_watch.py` needs them) |
| 09:45–12:30 | entry window |
| on trigger | `/trader-exit` → `/trader-budget` → `/trader-risk` → **your yes** → `angel.py place ... --live` → premium watch (25s) |
| 15:15 | flat |

## Open decisions — answer before 09:15

1. **₹20,000 in Angel?** (it shows ₹0 now)
2. **Max loss ₹800 → raise to ₹1,500?** (800 = ₹12 stop on a Nifty lot, very tight)
3. **BankNifty level 62,000** ok?
4. `paper: true` stays until the first order — Angel has no paper account, every order is real.

## Safety (never skip)

Three gates for every order: trader-risk **PASS** for that exact order today → your explicit
**"yes"** in chat for that one order → the **Allow once** card. No background/scheduled orders.
Keys stay in `trader/state/angel.env`; never in chat, never in git.
