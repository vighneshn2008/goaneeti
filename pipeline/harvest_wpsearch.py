"""Headline metadata from the public search feeds of Goa news sites that run WordPress ( /?s=TERM&feed=rss2&paged=N ).
Title, outlet, date and link only; articles are not read. Output archive/newsfeed/wp_items.json (resumable). Pages are followed back to Jan 2022."""
import json, re, time, pathlib, html, threading, urllib.request, urllib.parse, email.utils
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R / "archive/newsfeed/wp_items.json"
D = json.loads((R / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))["directory"]
BANNED = {"taleigao", "ponda"}
SITES = {"Gaonkaari": "https://gaonkaari.com", "Ink Goa": "https://inkgoa.com", "O Heraldo": "https://www.heraldgoa.in", "Goa News Hub": "https://goanewshub.com",
         "Goemkarponn": "https://goemkarponn.com", "Navhind Times": "https://www.navhindtimes.in", "GoaNews": "https://www.goanews.com"}
def nm(n): n = n.split("alias")[-1] if "alias" in n else n; return re.sub(r"^(shri|smt|dr|adv)\.?\s+", "", n.strip(), flags=re.I)
TERMS = {}
for d in D:
    if d["ac"].lower() in BANNED: continue
    TERMS[d["ac"]] = d["ac_no"]
    if len(nm(d["mla"]).split()) >= 2: TERMS[nm(d["mla"])] = d["ac_no"]
def get(u):
    for i in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode("utf8", "ignore")
        except urllib.error.HTTPError as e:
            if e.code == 404: return ""
            time.sleep(4)
        except Exception: time.sleep(4)
    return ""
S = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {"items": {}, "_done": []}
L = threading.Lock()
def work(job):
    site, base, term, ac = job; key = site + "|" + term
    for pg in range(1, 9):
        r = get(f"{base}/?s={urllib.parse.quote(term)}&feed=rss2&paged={pg}")
        its = re.findall(r"<item>(.*?)</item>", r, re.S)
        if not its: break
        old = False
        for it in its:
            t = re.search(r"<title>(.*?)</title>", it, re.S); l = re.search(r"<link>(.*?)</link>", it, re.S); d = re.search(r"<pubDate>(.*?)</pubDate>", it)
            if not (t and l and d): continue
            try: dt = email.utils.parsedate_to_datetime(d.group(1)).strftime("%Y-%m-%d")
            except Exception: continue
            tt = html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", t.group(1))).strip()
            if dt < "2022-01-01": old = True; continue
            if term.lower() not in tt.lower(): continue
            with L: S["items"].setdefault(l.group(1).strip(), dict(title=tt, source=site, date=dt, link=l.group(1).strip(), snippet="", acs=[ac]))
        if old or len(its) < 10: break
        time.sleep(0.5)
    with L: S["_done"].append(key); json.dump(S, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
jobs = [(s, b, t, ac) for s, b in SITES.items() for t, ac in TERMS.items() if s + "|" + t not in S["_done"]]
with ThreadPoolExecutor(5) as ex: list(ex.map(work, jobs))
print(len(S["items"]), "headlines")
