import sys, csv, datetime as dt, time
sys.path.insert(0, "tools")
import fetch_results as F
rows = list(csv.DictReader(open("malaysia_4d_draws_2021-2026.csv", encoding="utf-8-sig")))
C = F.COLS[3:]
since = "2026-08-01"
for name, fn in (("Da Ma Cai 1+3D", F.fetch_damacai), ("Magnum 4D", F.fetch_magnum)):
    todo = [r for r in rows if r["operator"] == name and r["date"] >= since]
    ok = bad = err = 0
    for r in todo:
        day = dt.date.fromisoformat(r["date"])
        try:
            x = None
            for _ in range(2):
                try: x = fn(day); break
                except Exception as e: last = e; time.sleep(2)
            if not x: err += 1; print("NOFETCH", name, r["date"]); continue
            now = x["top"] + x["sp"] + x["co"]; old = [r[c] for c in C]
            if now == old: ok += 1
            else:
                bad += 1
                print("DIFF", name, r["date"], "same-set" if sorted(now) == sorted(old) else "different-numbers", "saved top", old[:3], "source top", now[:3],
                      "pos", [i for i in range(23) if now[i] != old[i]])
        except Exception as e:
            err += 1; print("ERR", name, r["date"], type(e).__name__, e)
        time.sleep(0.4)
    print("SUMMARY", name, "checked", len(todo), "ok", ok, "diff", bad, "unfetched", err)
