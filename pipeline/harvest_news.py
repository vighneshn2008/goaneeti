"""Collect news HEADLINES (title, outlet, date, link) about the three MLAs and constituencies from Google News RSS, month by month.
Only metadata is kept; articles are not copied. Each item is later registered as a source and a claim 'was covered in <outlet> on <date>' (single-source, headline-level)."""
import re, json, time, html, datetime, urllib.request, urllib.parse, pathlib, email.utils
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "archive/newsfeed/news_items.json"
Q = {16: ['"Premendra Shet"', 'Mayem MLA', 'Mayem constituency', 'Mayem Bicholim'], 3: ['"Chandrakant Shetye"', 'Bicholim MLA', 'Bicholim constituency', 'Bicholim taluka'], 17: ['Sanquelim MLA', 'Sanquelim constituency', '"Pramod Sawant" Sanquelim', 'Sanquelim Sankhali']}
items = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {}
def months(a, b):
    y, m = a
    while (y, m) <= b:
        ny, nm = (y + (m == 12), m % 12 + 1); yield f"{y}-{m:02d}-01", f"{ny}-{nm:02d}-01"; y, m = ny, nm
done = set(items.get("_done", [])); items.setdefault("_done", []); items.setdefault("items", {})
for ac, qs in Q.items():
    for q in qs:
        for a, b in months((2022, 3), (2026, 12)):
            key = f"{ac}|{q}|{a}"
            if key in done: continue
            url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(f"{q} after:{a} before:{b}") + "&hl=en-IN&gl=IN&ceid=IN:en"
            try: x = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; GoaNeetiResearch/0.1)"}), timeout=40).read().decode("utf8")
            except Exception as e: print("ERR", key, e); time.sleep(5); continue
            for it in re.findall(r"<item>(.*?)</item>", x, re.S):
                g = lambda t: (re.search(rf"<{t}[^>]*>(.*?)</{t}>", it, re.S) or [None, ""])[1]
                title = html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", g("title"))).strip(); src = html.unescape(g("source")).strip()
                if src and title.endswith(" - " + src): title = title[: -len(src) - 3]
                d = email.utils.parsedate_to_datetime(g("pubDate")).date().isoformat() if g("pubDate") else None
                k = re.sub(r"[^a-z0-9]", "", title.lower())[:80] + "|" + (src or "")
                e = items["items"].setdefault(k, dict(title=title, source=src, date=d, link=html.unescape(g("link")), acs=[]))
                if ac not in e["acs"]: e["acs"].append(ac)
            items["_done"].append(key); time.sleep(1.1)
        OUT.write_text(json.dumps(items, ensure_ascii=False), encoding="utf8"); print(ac, q, len(items["items"]), flush=True)
