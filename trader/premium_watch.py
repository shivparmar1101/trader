"""Live watch: NSE index option premium (option-chain via cached cookies).
Usage: premium_watch.py SYMBOL STRIKE EXPIRY STOP TARGET
  e.g. premium_watch.py NIFTY 22750 03-Nov-2026 152 200
Exits (so the shell notifies the agent) on stop, target or flat-by."""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime

SYMBOL = sys.argv[1] if len(sys.argv) > 1 else "BANKNIFTY"
STRIKE = int(sys.argv[2]) if len(sys.argv) > 2 else 55000
EXPIRY = sys.argv[3] if len(sys.argv) > 3 else "23-Nov-2026"
STOP = float(sys.argv[4]) if len(sys.argv) > 4 else 612.0
TARGET = float(sys.argv[5]) if len(sys.argv) > 5 else 711.0

COOKIES = os.environ.get("NSE_COOKIES", "")
UA = os.environ.get("NSE_UA", "Mozilla/5.0")


def quote():
    url = ("https://www.nseindia.com/api/option-chain-v3?type=Indices"
           "&symbol=" + SYMBOL + "&expiry=" + urllib.parse.quote(EXPIRY))
    req = urllib.request.Request(url, headers={
        "Cookie": COOKIES, "User-Agent": UA, "Accept": "application/json",
        "Referer": "https://www.nseindia.com/option-chain"})
    with urllib.request.urlopen(req, timeout=15) as r:
        d = json.load(r)
    rec = d.get("records") or {}
    for x in rec.get("data") or []:
        if x.get("strikePrice") == STRIKE and x.get("CE"):
            ce = x["CE"]
            return ce.get("lastPrice"), ce.get("bidprice"), ce.get("askPrice"), rec.get("underlyingValue")
    return None, None, None, rec.get("underlyingValue")


fail = 0
while True:
    now = datetime.now()
    try:
        ltp, bid, ask, spot = quote()
        fail = 0
        if ltp is not None:
            print("%s %s %d CE premium %.1f (bid %.1f ask %.1f) spot %s" %
                  (now.strftime("%H:%M"), SYMBOL, STRIKE, ltp, bid or 0, ask or 0, spot), flush=True)
            if ltp <= STOP:
                print("STOPZONE: %s %d CE %.1f <= %.0f - EXIT NOW" % (SYMBOL, STRIKE, ltp, STOP), flush=True)
                break
            if ltp >= TARGET:
                print("TARGETZONE: %s %d CE %.1f >= %.0f - SELL NOW" % (SYMBOL, STRIKE, ltp, TARGET), flush=True)
                break
    except Exception as e:
        fail += 1
        print("%s err(%d) %s" % (now.strftime("%H:%M"), fail, type(e).__name__), flush=True)
        if fail >= 10:
            print("PREMIUM_SOURCE_DEAD: cookies expired - fall back to spot watch", flush=True)
            break
    if now.hour >= 15 and now.minute >= 12:
        print("FLATBY: 15:15 pase - exit karo", flush=True)
        break
    time.sleep(25)
