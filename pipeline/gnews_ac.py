"""Date-windowed headline harvest (fixes the recency skew of plain Bing News queries).
python pipeline/gnews_ac.py <ac_no> ["extra term" ...]   Public Google News RSS search, one query per quarter 2022-Q1..2026-Q4 per term/topic; headline metadata only (title, outlet, date, link).
Adds to archive/newsfeed/bing_all.json (same schema as bing_ac.py). Only keeps items whose title names the constituency or MLA."""
import json, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET, email.utils, pathlib, datetime
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R / "archive/newsfeed/bing_all.json"
D = json.loads((R / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))["directory"]
ac = int(sys.argv[1]); row = next(d for d in D if d["ac_no"] == ac)
if row["ac"].lower() in ("taleigao", "ponda"): sys.exit("excluded")
def nm(n): n = n.split("alias")[-1] if "alias" in n else n; return re.sub(r"^(shri|smt|dr|adv)\.?\s+", "", n.strip(), flags=re.I)
acname = row["ac"]; mla = nm(row["mla"]); extra = sys.argv[2:]
KEEP = [acname.lower(), mla.lower()] + [e.lower() for e in extra]
TOPICS = ["", "MLA"]
wins = []
for y in range(2022, 2027):
    for q in range(4):
        a = datetime.date(y, 1 + 3 * q, 1); b = datetime.date(y + (q == 3), 1 + (3 * q + 3) % 12, 1)
        if b <= datetime.date(2022, 3, 10) or a > datetime.date(2026, 12, 31): continue
        wins.append((max(a, datetime.date(2022, 3, 10)), b))
db = json.load(open(OUT, encoding="utf8")); items = db["items"]; new = 0; per = {}
jobs = [(acname, t) for t in TOPICS] + [(mla, "")] + [(e, "") for e in extra]
for term, topic in jobs:
    for a, b in wins:
        q = f"{term} {topic} after:{a} before:{b}".replace("  ", " ")
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q, "hl": "en-IN", "gl": "IN", "ceid": "IN:en"})
        root = None
        for attempt in range(3):
            try: root = ET.fromstring(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GoaNeeti-research/0.1"}), timeout=25).read()); break
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    print("429 backoff", q, flush=True); time.sleep(120 * (attempt + 1)); continue
                print("ERR", q, e, flush=True); break
            except Exception as e: print("ERR", q, e, flush=True); time.sleep(4); break
        if root is None:
            if attempt == 2: json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False); sys.exit("rate-limited; stopped")
            continue
        for it in root.iter("item"):
            full = (it.findtext("title") or "").strip(); m = re.match(r"^(.*) - ([^-]+)$", full); ti, src = (m.group(1).strip(), m.group(2).strip()) if m else (full, "")
            try: d = email.utils.parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
            except Exception: continue
            if not ti or d < "2022-03-10" or not any(k in ti.lower() for k in KEEP): continue
            kk = re.sub(r"[^a-z0-9]", "", ti.lower())[:90] + "|" + src
            if kk in items: continue
            items[kk] = dict(title=ti, source=src, date=d, link=it.findtext("link") or "", snippet="", acs=[ac]); new += 1; per[d[:4]] = per.get(d[:4], 0) + 1
        time.sleep(5)
    json.dump(db, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
print("new", new, dict(sorted(per.items())))
