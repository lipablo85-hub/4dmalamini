import sys, json, datetime as dt
sys.path.insert(0, "tools")
import fetch_results as F
t = F.check4d_text()
for d in (dt.date(2026, 12, 16), dt.date(2026, 12, 13)):
    print("MAG", d, json.dumps(F.parse_check4d_magnum(t, d)))
print("TOTO", json.dumps(F.parse_check4d_toto(t, dt.date(2026, 12, 16))))
print("FETCH", json.dumps(F.fetch_magnum(dt.date(2026, 12, 16))))
print("GOLD", json.dumps(F.parse_check4d_extras(t, dt.date(2026, 12, 16)).get("M", {}).get("gold")))
