"""Month-by-month Bing News RSS sweep (headline, outlet, date, link, feed snippet only; articles never read).
Search ranks by recency, so each query names a month and year to pull older items. Usage: python pipeline/news_months.py [ac_no ...]
Output: archive/newsfeed/bing_months.json (resumable)."""
import json, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET, email.utils, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R / "archive/newsfeed/bing_months.json"
BANNED = {"taleigao", "ponda"}
D = json.loads((R / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))["directory"]
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
def mla(n): return re.sub(r"^(Shri|Smt|Dr|Adv)\.?\s+", "", n.replace(" alias ", " | ").split("|")[-1].strip() if "alias" in n else n).strip()
db = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {"items": {}, "_done": []}
want = [int(a) for a in sys.argv[1:]] or [19, 3, 16, 17, 8]
YM = [(y, m) for y in (2022, 2023, 2024, 2025) for m in range(12)]
for ac in want:
    d = next(x for x in D if x["ac_no"] == ac)
    if d["ac"].lower() in BANNED: continue
    for n in (mla(d["mla"]), d["ac"]):
        for y, m in YM:
            q = f"{n} Goa {MON[m]} {y}"; k = f"{ac}|{q}"
            if k in db["_done"]: continue
            url = "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss", "mkt": "en-IN"})
            try: root = ET.fromstring(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())
            except Exception as e: print("ERR", k, str(e)[:40], flush=True); time.sleep(5); continue
            for it in root.iter("item"):
                ti = (it.findtext("title") or "").strip(); lk = it.findtext("link") or ""
                mm = re.search(r"[?&]url=([^&]+)", lk); lk = urllib.parse.unquote(mm.group(1)) if mm else lk
                src = next((c.text for c in it if c.tag.endswith("Source")), "")
                try: dt = email.utils.parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
                except Exception: continue
                if not ti or dt < "2022-01-01": continue
                kk = re.sub(r"[^a-z0-9]", "", ti.lower())[:90] + "|" + (src or "")
                e = db["items"].setdefault(kk, dict(title=ti, source=src, date=dt, link=lk, snippet=re.sub(r"\s+", " ", it.findtext("description") or "").strip(), acs=[]))
                if ac not in e["acs"]: e["acs"].append(ac)
            db["_done"].append(k); print(k, len(db["items"]), flush=True)
            if len(db["_done"]) % 8 == 0: json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
            time.sleep(1.3)
json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False); print("DONE", len(db["items"]))
