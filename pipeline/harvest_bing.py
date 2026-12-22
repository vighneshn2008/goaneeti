"""Collect news headline metadata (title, outlet, date, link) from Bing News RSS for the three profiled MLAs' constituencies.
Headline-level only: articles are not read or summarised. Output: archive/newsfeed/bing_items.json (resumable)."""
import json, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET, email.utils, datetime, pathlib
OUT = pathlib.Path(__file__).resolve().parents[1] / "archive/newsfeed/bing_items.json"
NAMES = {3: ["Bicholim", "Chandrakant Shetye"], 16: ["Mayem", "Maem", "Premendra Shet"], 17: ["Sanquelim", "Pramod Sawant Sanquelim", "Chief Minister Pramod Sawant"]}
TOPICS = ["MLA", "road", "hospital", "water supply", "electricity", "school", "bridge", "ferry", "illegal", "protest", "inaugurates", "foundation stone", "mining", "flood", "market", "bus", "garbage", "farmers", "police", "assembly", "BJP", "development", "Panchayat", "fire", "college", "sports", "festival", "traffic", "land", "scheme", "tourism", "complaint", "Zilla Panchayat", "industrial estate", "corruption", "budget", "demands", "sanctioned", "tender", "health centre"]
db = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {"items": {}, "_done": []}
def key(t): return re.sub(r"[^a-z0-9]", "", t.lower())[:90]
def run():
    for ac, names in NAMES.items():
        for n in names:
            for t in [""] + TOPICS:
                q = f'{n} {t}'.strip(); k = f"{ac}|{q}"
                if k in db["_done"]: continue
                url = "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss", "mkt": "en-IN"})
                try:
                    x = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read()
                    root = ET.fromstring(x)
                except Exception as e:
                    print("ERR", k, e, flush=True); time.sleep(4); continue
                got = 0
                for it in root.iter("item"):
                    ti = (it.findtext("title") or "").strip(); lk = it.findtext("link") or ""
                    m = re.search(r"[?&]url=([^&]+)", lk); lk = urllib.parse.unquote(m.group(1)) if m else lk
                    src = it.findtext("{https://www.bing.com/news/search?q=%s&format=rss}Source" % urllib.parse.quote_plus(q)) or next((c.text for c in it if c.tag.endswith("Source")), "")
                    pd = it.findtext("pubDate"); d = None
                    try: d = email.utils.parsedate_to_datetime(pd).date().isoformat()
                    except Exception: pass
                    de = re.sub(r"\s+", " ", it.findtext("description") or "").strip()
                    kk = key(ti) + "|" + (src or "")
                    if not ti or not d or d < "2022-03-10": continue
                    e = db["items"].setdefault(kk, dict(title=ti, source=src, date=d, link=lk, snippet=de, acs=[]))
                    if ac not in e["acs"]: e["acs"].append(ac); got += 1
                db["_done"].append(k); print(k, got, len(db["items"]), flush=True)
                if len(db["_done"]) % 10 == 0: json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
                time.sleep(1.2)
    json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
run()
