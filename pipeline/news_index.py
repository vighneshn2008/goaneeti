"""Build web/newsfeed.json: a headline index (title, outlet, date, link) of news that names the MLAs or constituencies.
Items are kept only if the headline or the feed's own snippet names the MLA or constituency. Headlines are not claims: nothing is summarised or read in full."""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; N = R / "archive/newsfeed"
KEY = {3: r"bicholim|chandrakant shetye|dr\.? shetye", 16: r"ma[yi]em|premendra shet", 17: r"sanquelim|pramod sawant"}
OWN = {3: r"bicholim|chandrakant shetye", 16: r"ma[yi]em|premendra shet", 17: r"sanquelim|pramod sawant"}
items = {}
def add(t, src, d, link, snip, acs):
    t = re.sub(r"\s+[-–|]\s+[^-–|]{3,40}$", "", t).strip()
    txt = (t + " " + (snip or "")).lower(); hit = [a for a in KEY if re.search(KEY[a], txt)]
    if not hit: return
    k = re.sub(r"[^a-z0-9]", "", t.lower())[:80]
    if k in items: items[k]["acs"] = sorted(set(items[k]["acs"]) | set(hit)); return
    items[k] = dict(t=t, s=src, d=d, u=link, acs=sorted(hit))
for f in ("bing_items.json", "news_items.json", "gdelt_items.json", "sites_items.json"):
    p = N / f
    if not p.exists(): continue
    for v in json.load(open(p, encoding="utf8"))["items"].values(): add(v["title"], v.get("source", ""), v["date"], v["link"], v.get("snippet", ""), v.get("acs", []))
out = sorted(items.values(), key=lambda x: x["d"], reverse=True)
json.dump(dict(n=len(out), items=out), open(R / "web/newsfeed.json", "w", encoding="utf8"), ensure_ascii=False)
import collections; print(len(out), collections.Counter(a for x in out for a in x["acs"]), collections.Counter(x["d"][:4] for x in out))
