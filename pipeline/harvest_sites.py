"""Headline metadata from the public search feeds of Goa news sites (WordPress ?s=...&feed=rss2, paged).
Headline, date and link only; articles are not read or summarised. Output: archive/newsfeed/sites_items.json (resumable)."""
import json, re, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET, email.utils, pathlib
OUT = pathlib.Path(__file__).resolve().parents[1] / "archive/newsfeed/sites_items.json"
SITES = {"Gaonkaari": "https://gaonkaari.com/", "Ink Goa": "https://inkgoa.com/", "Navhind Times": "https://www.navhindtimes.in/"}
Q = {3: ["Bicholim", "Chandrakant Shetye"], 16: ["Mayem", "Premendra Shet"], 17: ["Sanquelim", "Pramod Sawant Sanquelim"]}
db = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {"items": {}, "_done": []}
for name, base in SITES.items():
    for ac, qs in Q.items():
        for q in qs:
            for pg in range(1, 41):
                k = f"{name}|{ac}|{q}|{pg}"
                if k in db["_done"]: continue
                url = base + "?" + urllib.parse.urlencode({"s": q, "feed": "rss2", "paged": pg})
                try: root = ET.fromstring(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())
                except Exception as e: print("END", k, str(e)[:40], flush=True); break
                its = list(root.iter("item"))
                if not its: break
                for it in its:
                    t = (it.findtext("title") or "").strip(); lk = it.findtext("link") or ""
                    try: d = email.utils.parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
                    except Exception: continue
                    if d < "2022-03-10" or not t: continue
                    kk = re.sub(r"[^a-z0-9]", "", t.lower())[:90]
                    e = db["items"].setdefault(kk, dict(title=t, source=name, date=d, link=lk, snippet=re.sub(r"<[^>]+>", " ", it.findtext("description") or "")[:400], acs=[]))
                    if ac not in e["acs"]: e["acs"].append(ac)
                db["_done"].append(k); print(k, len(its), len(db["items"]), flush=True); time.sleep(1.5)
            json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
