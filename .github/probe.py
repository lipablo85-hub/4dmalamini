import sys, json, datetime as dt, urllib.request
sys.path.insert(0, "tools")
import fetch_results as F
day = dt.date(2026, 12, 16)
try:
    raw = F.get(f"https://www.magnum4d.my/results/past/between-dates/null/{day:%Y-%m-%d}/3", {"Accept": "application/json", "Referer": "https://www.magnum4d.my/results/draw-results"})
    j = json.loads(raw); print("MAGNUM API items", len(j)); [print("  ", it.get("DrawDate"), it.get("DrawID"), it.get("FirstPrize"), it.get("SecondPrize"), it.get("ThirdPrize"), sum(1 for k in it if (k.startswith("Special") or k.startswith("Console")) and it[k])) for it in j[:3]]
except Exception as e: print("MAGNUM API ERR", type(e).__name__, e)
t = F.check4d_text()
for k in ("Magnum 4D", "Magnum Jackpot Gold", "4D Jackpot Gold", "Magnum Life"):
    i = t.find(k); print("CHECK4D", k, repr(t[i:i+380]) if i >= 0 else None)
print("EXTRAS M", json.dumps(F.parse_check4d_extras(t, day).get("M"), ensure_ascii=False))
try:
    r = urllib.request.urlopen(urllib.request.Request("https://www.4dmalamini.com/api/live", headers={"User-Agent": "Mozilla/5.0"}), timeout=20)
    L = json.loads(r.read()); print("LIVE M", json.dumps(L.get("ops", {}).get("M"), ensure_ascii=False)[:400])
except Exception as e: print("LIVE ERR", e)
