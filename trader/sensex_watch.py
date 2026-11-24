"""Live watch: SENSEX spot via BSE real-time API (senses proxy for 74000CE premium).
Exits (so the agent gets notified and messages the user) on target/stop zone or flat-by."""
import json
import time
import urllib.request
from datetime import datetime

HDRS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.7977.167 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.bseindia.com/markets/Derivatives/DeriReports/optionchain.aspx",
    "Origin": "https://www.bseindia.com",
    "Accept-Language": "en-US,en;q=0.9",
}

# entry 78 (premium) when spot ~73,816; strike 74000; expiry today
STOP_SPOT = 73740.0    # premium est <=60 - EXIT NOW zone
TARGET_SPOT = 74030.0  # premium est ~85-95 - SELL zone
WARN_HI = 73950.0      # approaching target
WARN_LO = 73800.0      # premium near stop


def spot():
    r = urllib.request.urlopen(urllib.request.Request(
        "https://api.bseindia.com/RealTimeBseIndiaAPI/api/GetSensexDatanew/w",
        headers=HDRS), timeout=10)
    d = json.load(r)[0]
    return float(d["ltp"].replace(",", "")), d["dttm"]


fail = 0
last_state = ""
while True:
    now = datetime.now()
    try:
        s, dttm = spot()
        fail = 0
        print("%s SENSEX %.2f (bse %s)" % (now.strftime("%H:%M"), s, dttm), flush=True)
        if s <= STOP_SPOT:
            print("STOPZONE: SENSEX %.2f <= %.0f - 74000CE EXIT NOW (premium est 50-60)" % (s, STOP_SPOT), flush=True)
            break
        if s >= TARGET_SPOT:
            print("TARGETZONE: SENSEX %.2f >= %.0f - 74000CE SELL NOW (premium est 85+)" % (s, TARGET_SPOT), flush=True)
            break
        st = "hi" if s >= WARN_HI else ("lo" if s <= WARN_LO else "")
        if st and st != last_state:
            print("WARN-%s: %.2f - 74000CE near %s line, watch app" % (st.upper(), s, "target" if st == "hi" else "stop"), flush=True)
            last_state = st
        elif not st:
            last_state = ""
    except Exception as e:
        fail += 1
        print("%s err(%d) %s" % (now.strftime("%H:%M"), fail, type(e).__name__), flush=True)
        if fail >= 12:
            print("SOURCE_DEAD: BSE api blocked - fall back to user app LTP", flush=True)
            break
    if now.hour >= 15 and now.minute >= 12:
        print("FLATBY: 15:15 - exit karo, expiry day no carry", flush=True)
        break
    time.sleep(18)
