"""Headline metadata (title, outlet domain, date, link) from the GDELT DOC 2.0 API, quarter by quarter, Mar 2022 - Dec 2026,
for the three constituencies and MLAs. Headline-level only. Output: archive/newsfeed/gdelt_items.json (resumable)."""
import json, re, time, urllib.parse, urllib.request, pathlib, datetime
OUT = pathlib.Path(__file__).resolve().parents[1] / "archive/newsfeed/gdelt_items.json"
Q = {3: ['Bicholim', '"Chandrakant Shetye"'], 16: ['Mayem', '"Premendra Shet"', 'Maem Goa'], 17: ['Sanquelim', '"Pramod Sawant" Sanquelim']}
db = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {"items": {}, "_done": []}
retry = []; spans = []; y, m = 2022, 3
while (y, m) <= (2025, 12):
    e = (y, m + 2) if m + 2 <= 12 else (y + 1, m + 2 - 12); spans.append((f"{y}{m:02d}01000000", f"{e[0]}{e[1]:02d}28235959")); m += 3
    if m > 12: y, m = y + 1, m - 12
for ac, qs in Q.items():
    for q in qs:
        for s, e in spans:
            k = f"{ac}|{q}|{s}"
            if k in db["_done"]: continue
            url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode({"query": q + " sourcecountry:IN", "mode": "artlist", "format": "json", "maxrecords": 250, "startdatetime": s, "enddatetime": e})
            try:
                raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=45).read().decode("utf8", "ignore")
                arts = json.loads(raw).get("articles", []) if raw.strip().startswith("{") else None
            except Exception as ex:
                print("ERR", k, str(ex)[:50], flush=True); time.sleep(150); retry.append(1)
                if len(retry) > 3: raise SystemExit("too many errors, stopping; rerun later (resumable)")
                continue
            if arts is None: print("THROTTLED", k, flush=True); time.sleep(10); continue
            for a in arts:
                d = a["seendate"][:8]; d = f"{d[:4]}-{d[4:6]}-{d[6:]}"; t = a["title"].strip()
                kk = re.sub(r"[^a-z0-9]", "", t.lower())[:90]
                it = db["items"].setdefault(kk, dict(title=t, source=a.get("domain", ""), date=d, link=a["url"], snippet="", acs=[]))
                if ac not in it["acs"]: it["acs"].append(ac)
            db["_done"].append(k); print(k, len(arts), len(db["items"]), flush=True)
            json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False); time.sleep(25); retry.clear()
