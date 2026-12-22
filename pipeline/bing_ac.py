"""Targeted Bing News RSS headline harvest for one constituency: python pipeline/bing_ac.py <ac_no> "term1" "term2" ... ; adds to archive/newsfeed/bing_all.json (headline metadata only)."""
import json, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET, email.utils, pathlib
OUT = pathlib.Path(__file__).resolve().parents[1] / "archive/newsfeed/bing_all.json"
ac = int(sys.argv[1]); names = sys.argv[2:]
TOPICS = ["", "MLA", "road", "hospital", "water", "electricity", "school", "bridge", "illegal", "protest", "inaugurates", "foundation stone", "market", "garbage", "farmers", "police", "traffic", "flood", "congress", "BJP"]
db = json.load(open(OUT, encoding="utf8")); items = db["items"]; new = 0
for n in names:
    for t in TOPICS:
        q = f"{n} {t}".strip(); url = "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss", "mkt": "en-IN"})
        try: root = ET.fromstring(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())
        except Exception as e: print("ERR", q, e, flush=True); time.sleep(3); continue
        for it in root.iter("item"):
            ti = (it.findtext("title") or "").strip(); lk = it.findtext("link") or ""; m = re.search(r"[?&]url=([^&]+)", lk); lk = urllib.parse.unquote(m.group(1)) if m else lk
            src = next((c.text for c in it if c.tag.endswith("Source")), ""); d = None
            try: d = email.utils.parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
            except Exception: pass
            kk = re.sub(r"[^a-z0-9]", "", ti.lower())[:90] + "|" + (src or "")
            if not ti or not d or d < "2022-03-10" or kk in items: continue
            items[kk] = dict(title=ti, source=src, date=d, link=lk, snippet=re.sub(r"\s+", " ", it.findtext("description") or "").strip(), acs=[ac]); new += 1
        time.sleep(1.0)
json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False); print("new", new)
