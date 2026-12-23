"""Build web/newsfeed.json: a headline index (title, outlet, date, link) of news that names the MLAs or constituencies.
Items are kept only if the headline or the feed's own snippet names the MLA or constituency. Headlines are not claims: nothing is summarised or read in full."""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; N = R / "archive/newsfeed"
D = json.loads((R / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))["directory"]
BANNED = {"taleigao", "ponda"}
def _nm(n): n = n.split("alias")[-1] if "alias" in n else n; return re.sub(r"^(shri|smt|dr|adv)\.?\s+", "", n.strip(), flags=re.I)
KEY = {d["ac_no"]: re.escape(d["ac"].lower()) + "|" + re.escape(_nm(d["mla"]).lower()) for d in D if d["ac"].lower() not in BANNED}
KEY[3] = r"bicholim|chandrakant shetye"; KEY[16] = r"ma[yi]em|premendra shet"; KEY[17] = r"sanquelim|pramod sawant"
KEY[13] = r"st\.? cruz|santa cruz|rodolfo fernandes|rudolf fernandes|chimbel|merces"
KEY[35] = r"(?<![a-z])velim|cruz silva"
OWN = {3: r"bicholim|chandrakant shetye", 16: r"ma[yi]em|premendra shet", 17: r"sanquelim|pramod sawant"}
items = {}
def add(t, src, d, link, snip, acs):
    t = re.sub(r"\s+[-–|]\s+[^-–|]{3,40}$", "", t).strip()
    txt = (t + " " + (snip or "")).lower()
    if re.search(r"taleigao|taleigaon|ponda", txt): return   # editorial exclusions: two constituencies not shown
    hit = [a for a in KEY if re.search(KEY[a], txt)]
    if not hit: return
    k = re.sub(r"[^a-z0-9]", "", t.lower())[:80]
    if k in items: items[k]["acs"] = sorted(set(items[k]["acs"]) | set(hit)); return
    items[k] = dict(t=t, s=src, d=d, u=link, acs=sorted(hit))
for f in ("bing_items.json", "news_items.json", "gdelt_items.json", "sites_items.json", "bing_all.json", "bing_months.json", "youtube_items.json", "wp_items.json", "wp_years.json"):
    p = N / f
    if not p.exists(): continue
    for v in json.load(open(p, encoding="utf8"))["items"].values(): add(v["title"], v.get("source", ""), v["date"], v["link"], v.get("snippet", ""), v.get("acs", []))
out = sorted(items.values(), key=lambda x: x["d"], reverse=True)
json.dump(dict(n=len(out), items=out), open(R / "web/newsfeed.json", "w", encoding="utf8"), ensure_ascii=False)
import collections; print(len(out), collections.Counter(a for x in out for a in x["acs"]), collections.Counter(x["d"][:4] for x in out))
# outlets named on the first page, taken from the indexed headlines (nothing guessed)
def _norm(s):
    k = re.sub(r"[^a-z0-9]", "", s.lower().replace("(youtube)", "").replace(" on msn", ""))
    return {"oherald": "heraldgoa", "herald": "heraldgoa", "oheraldo": "heraldgoa", "heraldgoa": "heraldgoa", "thegoan": "thegoan", "goemkarponn": "goemkarponn", "navhindtimes": "navhindtimes", "thenavhindtimes": "navhindtimes", "goanewshub": "goanewshub"}.get(k, k)
_cnt = collections.Counter(); _name = {}; _yt = set()
for x in out:
    s = x.get("s") or ""
    if not s: continue
    k = _norm(s); _cnt[k] += 1
    if "(YouTube)" in s: _yt.add(k)
    if k not in _name or s.count("(YouTube)") or (s[:1].isupper() and not _name[k][:1].isupper()): _name[k] = s.replace(" (YouTube)", "")
_NICE = {"heraldgoa": "O Heraldo (Herald)", "thegoan": "The Goan", "goemkarponn": "Goemkarponn", "navhindtimes": "The Navhind Times", "goanewshub": "Goa News Hub", "goa365tv": "Goa 365 TV", "prudentmedia": "Prudent Media"}
_o = [dict(name=_NICE.get(k, _name[k]), n=c, youtube=k in _yt) for k, c in _cnt.most_common(14)]
json.dump(dict(outlets=_o, total_headlines=len(out)), open(R / "web/news_outlets.json", "w", encoding="utf8"), ensure_ascii=False)
print("outlets", [(o["name"], o["n"], o["youtube"]) for o in _o])
