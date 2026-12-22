"""Video titles (headline metadata only) from the public YouTube search pages of two Goa news channels: Goa 365 TV and Prudent Media.
Only titles that name a constituency or MLA are kept; the exact upload date comes from the video's public watch page. Nothing is watched or summarised.
Output archive/newsfeed/youtube_items.json (resumable)."""
import json, re, time, pathlib, urllib.request, urllib.parse
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R / "archive/newsfeed/youtube_items.json"
D = json.loads((R / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))["directory"]
BANNED = {"taleigao", "ponda"}
CH = {"Goa 365 TV": "https://www.youtube.com/@goa365tv", "Prudent Media": "https://www.youtube.com/user/prudentmediagoa"}
def nm(n): n = n.split("alias")[-1] if "alias" in n else n; return re.sub(r"^(shri|smt|dr|adv)\.?\s+", "", n.strip(), flags=re.I)
TERMS = {}
for d in D:
    if d["ac"].lower() in BANNED: continue
    TERMS[d["ac"]] = d["ac_no"]
    if len(nm(d["mla"]).split()) >= 2: TERMS[nm(d["mla"])] = d["ac_no"]
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en", "Cookie": "CONSENT=YES+1; SOCS=CAI"}), timeout=30).read().decode("utf8", "ignore")
        except Exception as e: time.sleep(6 * (i + 1))
    return ""
import threading
from concurrent.futures import ThreadPoolExecutor
S = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {"items": {}, "_done": []}
L = threading.Lock()
def work(job):
    ch, base, term, ac = job; key = ch + "|" + term
    r = get(base + "/search?query=" + urllib.parse.quote(term))
    m = re.search(r"ytInitialData\s*=\s*(\{.*?\});\s*</script>", r, re.S)
    if not m: print("no data", key); return
    for vid, title in re.findall(r'"videoRenderer":\{"videoId":"([\w-]{11})".*?"title":\{"runs":\[\{"text":"([^"]+)"', m.group(1)):
        if vid in S["items"] or term.lower() not in title.lower(): continue
        w = get("https://www.youtube.com/watch?v=" + vid); pd = re.search(r'"publishDate":"(\d{4}-\d{2}-\d{2})', w)
        if not pd: continue
        with L: S["items"][vid] = dict(title=json.loads('"' + title + '"') if "\\" in title else title, source=ch + " (YouTube)", date=pd.group(1), link="https://www.youtube.com/watch?v=" + vid, snippet="", acs=[ac])
    with L: S["_done"].append(key); json.dump(S, open(OUT, "w", encoding="utf8"), ensure_ascii=False)
jobs = [(ch, base, t, ac) for ch, base in CH.items() for t, ac in TERMS.items() if ch + "|" + t not in S["_done"]]
with ThreadPoolExecutor(6) as ex: list(ex.map(work, jobs))
print(len(S["items"]), "video titles")
