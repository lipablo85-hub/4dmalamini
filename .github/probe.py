import sys, json, datetime as dt, re
sys.path.insert(0, "tools")
import fetch_results as F
t = F.check4d_text()
print("len", len(t), "newlines", t.count("\n"))
for k in ("SportsToto 5D", "Da Ma Cai 3+3D", "Da Ma Cai 1+3D", "Magnum Jackpot Gold"):
    i = t.find(k); print("RAW", k, repr(t[i:i+420]))
for d in (dt.date(2026, 12, 13), dt.date(2026, 12, 16)):
    print(d, json.dumps(F.parse_check4d_extras(t, d), ensure_ascii=False))
