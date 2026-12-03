"""Read-only: NIFTY/BANKNIFTY option premium via Angel SmartAPI (searchScrip + ltpData).

Usage: python trader/chain.py "NIFTY 01-Dec-2026 26000 CE" [more queries...]
No orders are ever placed.
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

import logzero
import logging
logzero.loglevel(logging.CRITICAL)          # SDK logs headers (API key) - silence it

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("angelmod", ROOT / "trader" / "angel.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.load_env()

import pyotp
from SmartApi import SmartConnect

api = SmartConnect(api_key=os.environ["ANGEL_API_KEY"])
totp = pyotp.TOTP(os.environ["ANGEL_TOTP_SECRET"]).now()
data = api.generateSession(os.environ["ANGEL_CLIENT_CODE"].strip(),
                           os.environ["ANGEL_PASSWORD"].strip(), totp)
if not data.get("status"):
    print("LOGIN FAIL", data.get("message"))
    sys.exit(1)

queries = sys.argv[1:] or ["NIFTY 01-Dec-2026 26000 CE"]
for q in queries:
    try:
        r = api.searchScrip("NFO", q)
        rows = (r.get("data") or [])[:6]
        print("search:", q, "->", len(rows), "hits")
        for it in rows:
            tok = it.get("symboltoken")
            sym = it.get("tradingsymbol")
            ltp = None
            try:
                d2 = api.ltpData("NFO", sym, tok)
                ltp = ((d2.get("data") or {}) or {}).get("ltp")
            except Exception as e:
                ltp = "err:%s" % type(e).__name__
            print("   %-46s token=%s  LTP=%s" % (sym, tok, ltp))
    except Exception as e:
        print("search ERR", q, "->", str(e)[:200])
