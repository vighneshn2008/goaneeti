"""News headline sweep for ONE or ALL constituencies in the directory (Bing News RSS; headline, outlet, date, link, feed snippet only).
Usage: python pipeline/news_all.py [ac_no ...]   (no args = every directory constituency except those on the exclusion list)
Output: archive/newsfeed/bing_all.json (resumable). Articles are never read or summarised."""
import json, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET, email.utils, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R / "archive/newsfeed/bing_all.json"
BANNED = {"taleigao", "ponda"}   # never shown anywhere, per the project owner's instruction
D = json.loads((R / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))["directory"]
TOPICS = ["", "MLA", "road", "water supply", "hospital", "school", "protest", "inaugurates", "bridge", "development", "complaint", "mining", "market", "bus"]
def mla(n): return re.sub(r"^(Shri|Smt|Dr|Adv)\.?\s+", "", n.replace(" alias ", " | ").split("|")[-1].strip() if "alias" in n else n).strip()
db = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {"items": {}, "_done": []}
want = {int(a) for a in sys.argv[1:]}
for d in D:
    ac = d["ac_no"]
    if (want and ac not in want) or d["ac"].lower() in BANNED: continue
    names = [d["ac"], mla(d["mla"])]
    for n in names:
        for t in TOPICS if n == d["ac"] else TOPICS[:3]:
            q = f"{n} Goa {t}".strip(); k = f"{ac}|{q}"
            if k in db["_done"]: continue
            url = "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss", "mkt": "en-IN"})
            try: root = ET.fromstring(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())
            except Exception as e: print("ERR", k, str(e)[:40], flush=True); time.sleep(5); continue
            for it in root.iter("item"):
                ti = (it.findtext("title") or "").strip(); lk = it.findtext("link") or ""
                m = re.search(r"[?&]url=([^&]+)", lk); lk = urllib.parse.unquote(m.group(1)) if m else lk
                src = next((c.text for c in it if c.tag.endswith("Source")), "")
                try: dt = email.utils.parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
                except Exception: continue
                if not ti or dt < "2022-03-10": continue
                kk = re.sub(r"[^a-z0-9]", "", ti.lower())[:90] + "|" + (src or "")
                e = db["items"].setdefault(kk, dict(title=ti, source=src, date=dt, link=lk, snippet=re.sub(r"\s+", " ", it.findtext("description") or "").strip(), acs=[]))
                if ac not in e["acs"]: e["acs"].append(ac)
            db["_done"].append(k); print(k, len(db["items"]), flush=True)
            if len(db["_done"]) % 10 == 0: json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
            time.sleep(1.2)
json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
