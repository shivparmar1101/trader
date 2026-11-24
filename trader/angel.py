"""Angel One SmartAPI connector for the trader pack.

Credentials come from trader/state/angel.env (fill it in an editor yourself;
keys never go in chat and are never printed here).

Usage:
  python trader/angel.py whoami                       # login + profile + margins (read only)
  python trader/angel.py positions                    # open positions (read only)
  python trader/angel.py orderbook                    # today's orders (read only)
  python trader/angel.py quote --exchange NSE --symbol NIFTY --token 26000
  python trader/angel.py place --file trader/angel-order.json [--live]
  python trader/angel.py cancel --order-id <id> [--live]

An order is placed only when all three gates hold:
  1. trader/state/risk.json has a trader-risk PASS recorded TODAY for this order
     (same fingerprint, or the same symbol).
  2. trader/state/broker.json has your "yes" recorded TODAY for this order
     (ticket.py approve --index N --reply "yes").
  3. the OpenCode approval prompt for this command (Allow once) - set by you.

If trader/config.json still says "paper": true, place also needs an explicit
--live flag: Angel has no paper account, so every Angel order is real money.

Exit codes: 0 ok, 1 refused or failed.
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent      # D:\xampp\htdocs\trader
ENV_FILE = ROOT / "trader" / "state" / "angel.env"
CONFIG = ROOT / "trader" / "config.json"
RISK = ROOT / "trader" / "state" / "risk.json"
BROKER = ROOT / "trader" / "state" / "broker.json"


def fail(msg):
    print("REFUSED: " + msg)
    sys.exit(1)


def load_env():
    """Read KEY=VALUE lines from angel.env into os.environ (never printed)."""
    if not ENV_FILE.exists():
        fail("missing %s - fill it in an editor first" % ENV_FILE)
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        if v:
            os.environ.setdefault(k.strip(), v)
    missing = [k for k in ("ANGEL_CLIENT_CODE", "ANGEL_API_KEY")
               if not os.environ.get(k)]
    if not os.environ.get("ANGEL_TOTP_SECRET") and not os.environ.get("ANGEL_PASSWORD"):
        missing.append("ANGEL_TOTP_SECRET (or ANGEL_PASSWORD, if you prefer password login)")
    if missing:
        fail("fill these in %s: %s" % (ENV_FILE, ", ".join(missing)))


def client():
    """Log in with a fresh TOTP (the code changes every 30 seconds).

    The bundled SDK only knows loginByPassword, so the TOTP-only endpoint
    /rest/auth/angelbroking/user/v1/login is called directly; password login
    is the fallback when ANGEL_PASSWORD is filled in.
    """
    import requests
    from SmartApi.smartConnect import SmartConnect

    api = SmartConnect(api_key=os.environ["ANGEL_API_KEY"])
    try:                                   # the SDK logs full headers (with the
        import logging                     # API key) on any error - keep it quiet
        import logzero
        logzero.loglevel(logging.CRITICAL)
    except Exception:
        pass
    code = os.environ["ANGEL_CLIENT_CODE"]
    secret = os.environ.get("ANGEL_TOTP_SECRET", "")
    totp = ""
    if secret:
        import pyotp
        totp = pyotp.TOTP(secret).now()          # valid 30 seconds

    headers = {
        "Content-type": "application/json", "Accept": "application/json",
        "X-PrivateKey": api.api_key, "X-UserType": "USER", "X-SourceID": "WEB",
        "X-ClientLocalIP": api.clientLocalIP, "X-ClientPublicIP": api.clientPublicIP,
        "X-MACAddress": api.clientMacAddress,
    }
    attempts = []
    if os.environ.get("ANGEL_PASSWORD"):
        # documented flow: password + a fresh totp
        attempts.append(("https://apiconnect.angelone.in/rest/auth/angelbroking/user/v1/loginByPassword",
                         {"clientcode": code, "password": os.environ["ANGEL_PASSWORD"], "totp": totp}))
    if totp:
        attempts.append(("https://apiconnect.angelone.in/rest/auth/angelbroking/user/v1/login",
                         {"clientcode": code, "totp": totp}))

    last = "no attempt made"
    for url, body in attempts:
        try:
            r = requests.post(url, json=body, headers=headers, timeout=20)
            d = r.json()
        except Exception as e:
            last = "%s (%s)" % (type(e).__name__, url.rsplit("/", 1)[-1])
            continue
        if d.get("status"):
            data = d.get("data") or {}
            api.setAccessToken(data.get("jwtToken"))
            api.setRefreshToken(data.get("refreshToken"))
            api.setFeedToken(data.get("feedToken"))
            api.setUserId(data.get("clientcode") or code)
            return api
        last = d.get("message") or str(d)
    fail("login rejected: %s" % last)


def out(title, data):
    print(title)
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


def _flat(obj, pre=""):
    """Flatten nested dicts so fund keys at any depth can be picked out."""
    flat = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            flat.update(_flat(v, str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            flat.update(_flat(v, "%s[%d]" % (pre, i)))
    elif pre:
        flat[pre] = obj
    return flat


def cmd_whoami(api):
    prof = api.getProfile(api.refresh_token)
    d = (prof or {}).get("data") or {}
    print("LOGIN OK  client=%s  name=%s  email=%s  mobile=%s"
          % (d.get("clientcode"), d.get("name"), d.get("email"), d.get("mobile")))
    try:
        m = api.rmsLimit()                  # RMS limits = funds/margin snapshot
        md = (m or {}).get("data") or {}
        want = ("cashavailable", "cash", "marginused", "marginavailable",
                "payin", "payout", "networth", "collateral", "exposure")
        shown = {k: v for k, v in _flat(md).items()
                 if any(w in k.lower() for w in want)}
        out("funds / margin", shown or md)
    except Exception as e:                   # margins are a bonus, not the test
        print("funds: not read (%s)" % type(e).__name__)


def cmd_positions(api):
    d = (api.position() or {}).get("data") or []
    open_pos = [p for p in d if str(p.get("netqty", "0")) not in ("0", "")]
    out("open positions (%d)" % len(open_pos), open_pos)


def cmd_orderbook(api):
    d = (api.orderBook() or {}).get("data") or []
    rows = [{"symbol": o.get("tradingsymbol"), "side": o.get("transactiontype"),
             "status": o.get("status"), "qty": o.get("quantity"),
             "price": o.get("price"), "id": o.get("orderid"),
             "time": o.get("updatetime")} for o in d]
    out("order book (%d)" % len(rows), rows)


def cmd_quote(api, args):
    r = api.ltpData(args.exchange, args.symbol, args.token)
    out("quote %s %s" % (args.exchange, args.symbol), (r or {}).get("data") or r)


def gates(order):
    """Gate 1: a trader-risk PASS today. Gate 2: your yes recorded today."""
    today = date.today().isoformat()

    if not RISK.exists():
        fail("gate 1: no trader/state/risk.json - run /trader-risk first")
    risk = json.loads(RISK.read_text(encoding="utf-8"))
    if risk.get("date") != today:
        fail("gate 1: risk check is from %s, not today - run /trader-risk again" % risk.get("date"))
    sym = order.get("ticket_symbol") or (order.get("params") or {}).get("tradingsymbol", "")
    fp = order.get("fingerprint")
    passes = [r for r in risk.get("results", []) if r.get("verdict") == "PASS"]
    if fp:
        passes = [r for r in passes if r.get("fingerprint") == fp]
    elif sym:
        passes = [r for r in passes
                  if sym.lower() in str(r.get("symbol", "")).lower()
                  or str(r.get("symbol", "")).lower() in sym.lower()]
    if not passes:
        fail("gate 1: trader-risk has no PASS today for %s - run /trader-risk"
             % (fp or sym or "this order"))

    if not BROKER.exists():
        fail("gate 2: no trader/state/broker.json - record your yes with ticket.py approve")
    broker = json.loads(BROKER.read_text(encoding="utf-8"))
    yes = [r for r in broker.get("orders", [])
           if r.get("status") == "approved" and r.get("date") == today]
    if order.get("ticket_index"):
        yes = [r for r in yes if r.get("index") == order["ticket_index"]]
    elif sym:
        yes = [r for r in yes if sym.lower() in str(r.get("plain", "")).lower()]
    if not yes:
        fail("gate 2: no recorded yes for this order today - reply yes in the chat, "
             "then ticket.py approve --index N --reply \"yes\"")
    return passes[0], yes[0]


def cmd_place(api, args):
    if not args.file.exists():
        fail("order file not found: %s" % args.file)
    order = json.loads(args.file.read_text(encoding="utf-8"))
    params = dict(order.get("params") or {})
    if not params:
        fail("order file has no params block")

    cfg = json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}
    if cfg.get("paper", True) and not args.live:
        fail('config says paper=true and Angel has no paper account. '
             'Re-run with --live when you really mean a real order.')

    r1, r2 = gates(order)
    print("GATE 1 OK  trader-risk PASS today (%s)" % r1.get("reason", "fingerprint match"))
    print("GATE 2 OK  your yes recorded today: %s" % r2.get("plain"))
    print("GATE 3    OpenCode approval prompt - you click Allow once.")
    print("REAL ORDER: %s %s %s x%s @%s on %s"
          % (params.get("transactiontype"), params.get("tradingsymbol"),
             params.get("producttype"), params.get("quantity"),
             params.get("price") or "market", params.get("exchange")))

    oid = api.placeOrder(params)
    if not oid:
        fail("broker rejected the order (no order id returned)")
    print("PLACED  order id %s" % oid)
    return oid


def cmd_cancel(api, args):
    r = api.cancelOrder(args.order_id, args.variety)
    if isinstance(r, dict) and r.get("status"):
        print("CANCELLED  order id %s" % args.order_id)
    else:
        fail("cancel refused: %s" % (r.get("message") if isinstance(r, dict) else r))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import argparse
    p = argparse.ArgumentParser(description="Angel One SmartAPI (trader pack)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("whoami", "positions", "orderbook"):
        sub.add_parser(name)
    q = sub.add_parser("quote")
    q.add_argument("--exchange", default="NSE")
    q.add_argument("--symbol", required=True)
    q.add_argument("--token", required=True)
    pl = sub.add_parser("place")
    pl.add_argument("--file", type=Path, default=ROOT / "trader" / "angel-order.json")
    pl.add_argument("--live", action="store_true")
    c = sub.add_parser("cancel")
    c.add_argument("--order-id", required=True)
    c.add_argument("--variety", default="NORMAL")
    args = p.parse_args()

    load_env()
    api = client()
    if args.cmd == "whoami":
        cmd_whoami(api)
    elif args.cmd == "positions":
        cmd_positions(api)
    elif args.cmd == "orderbook":
        cmd_orderbook(api)
    elif args.cmd == "quote":
        cmd_quote(api, args)
    elif args.cmd == "place":
        cmd_place(api, args)
    elif args.cmd == "cancel":
        cmd_cancel(api, args)


if __name__ == "__main__":
    main()
