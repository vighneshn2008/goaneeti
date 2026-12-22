"""Build web/map.js: places named in questions / works / issues, pinned only where a gazetteer entry exists (OSM place nodes + cached Nominatim hits).
Nothing is guessed: text with no recognised place name is counted as 'no place named' and not pinned. Ponda and Taleigao are never shown."""
import json, re, html, collections, pathlib, datetime, statistics
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "archive"
BANNED = {"ponda", "taleigao"}
BROAD = {"bicholim", "mayem", "sanquelim", "mapusa", "panaji", "margao", "pernem", "mormugao", "vasco", "valpoi", "canacona", "quepem", "curchorem", "sanguem", "bardez", "satari", "tiswadi", "salcete"}
ALIAS = {"maem": "mayem", "sankhali": "sanquelim", "sanquelim sankhali": "sanquelim"}
STOP = {"market", "church", "station", "beach", "old", "new", "main", "road", "bridge", "temple", "school", "hospital", "college", "pale"}
def norm(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", html.unescape(re.sub(r"<[^>]+>", " ", t or "")).lower())).strip()

# ---- gazetteer ----
gaz = {}
for e in json.load(open(A / "osm_places_goa.json", encoding="utf8"))["elements"]:
    t = e["tags"]; n = t.get("name")
    if not n or t.get("place") == "locality": continue
    k = norm(n)
    if len(k) < 4 or k in STOP or k in BANNED: continue
    gaz.setdefault(k, dict(n=n, lat=round(e["lat"], 5), lon=round(e["lon"], 5), src="OpenStreetMap place node " + str(e["id"])))
for q, v in json.load(open(A / "nominatim_cache.json", encoding="utf8")).items():
    if not v or v[0]["typ"] in ("river", "station"): continue
    k = norm(q.split(",")[0])
    if len(k) < 4 or k in STOP or k in BANNED: continue
    gaz[k] = dict(n=q.split(",")[0], lat=round(v[0]["lat"], 5), lon=round(v[0]["lon"], 5), src="OpenStreetMap " + v[0]["osm"] + " (Nominatim search)")
for a, b in ALIAS.items():
    if b in gaz: gaz[a] = gaz[b]
pats = [(k, re.compile(r"\b" + re.escape(k) + r"\b")) for k in sorted(gaz, key=len, reverse=True)]

def places_in(text):
    t = norm(text); hit = []
    if any(re.search(r"\b" + b + r"\b", t) for b in BANNED): banned = True
    else: banned = False
    for k, p in pats:
        if p.search(t): hit.append(k)
    pid = []
    for k in hit:
        c = gaz[k]["n"]
        if c not in pid: pid.append(c)
    spec = [c for c in pid if norm(c) not in BROAD]
    return (spec if spec else pid)[:3], banned

TOPICS = [("Roads & transport", r"road|bridge|bypass|traffic|bus|transport|highway|flyover|pothole|rail"), ("Water & sanitation", r"water|pipeline|drain|sewage|sewer|sanitation|garbage|waste|toilet|lake"),
          ("Health", r"hospital|health|medical|doctor|clinic|ambulance|medicine|ayush|nurse|esi"), ("Education & skills", r"school|education|college|teacher|student|iti|skill|university|scholarship|anganwadi"),
          ("Mining & environment", r"mining|mineral|ore|forest|environment|wildlife|crz|eco|pollution|river|tree"), ("Power & energy", r"electric|power|solar|energy|wind|substation|transformer"),
          ("Land & housing", r"land|housing|house|sanad|conversion|property|plot|revenue|survey|tenant|mundkar"), ("Jobs & welfare", r"employ|job|recruit|vacanc|scheme|pension|welfare|subsid|labour|worker|dayanand|griha"),
          ("Law, police & courts", r"police|crime|court|law|drug|accident|cyber|fir|prison|jail|fire"), ("Agriculture & fisheries", r"farm|agricultur|fish|crop|cattle|animal|horticulture|paddy|veterinary|cashew|coconut"),
          ("Tourism, sports & culture", r"tourism|tourist|sport|culture|art|festival|heritage|fort|beach|stadium|museum|temple|church")]
def topic(t):
    t = norm(t)
    for n, r in TOPICS:
        if re.search(r, t): return n
    return "Other"

to17 = {}; items = []; unplaced = collections.Counter(); topics = {}; per_year = {}
import sys; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from facilities import F as FAC
FACRX = [(f[0], re.compile(f[7], re.I)) for f in FAC]
def add(kind, ac, owner, date, ref, title, text, extra=None):
    pl, banned = places_in(title + " " + text)
    if banned and not pl: return
    d = dict(k=kind, ac=ac, o=owner, d=date, r=ref, t=title, p=pl, tp=topic(title))
    ft = norm(title + " " + text)
    fl = [fid for fid, rx in FACRX if rx.search(ft)]
    if fl: d["f"] = fl
    if extra: d.update(extra)
    if not fl: unplaced[(kind, owner)] += 1
    if fl or ac or kind != "assembly": items.append(d)

OWNER_PAIRS = [(int(o), v[0]) for o, v in json.load(open(pathlib.Path(__file__).resolve().parent / "owners.json", encoding="utf8")).items()]
# ---- LAQs by the researched MLAs (full text) ----
own_items = {}
for o, ac in OWNER_PAIRS:
    for i in json.load(open(A / f"eassembly/laq_owner_{o}.json", encoding="utf8"))["items"]:
        if not i.get("detail"): continue
        d = i["detail"]; own_items[(o, i["application_id"])] = i
        add("laq", ac, o, i["inward"][:10], ("Starred " if d.get("QuestionType") == 1 else "Unstarred ") + str(d["QuestionNo"]), d["Title"].strip(), d.get("QuestionText") or "", dict(i=f"{o}-{i['application_id']}"))
        topics.setdefault(ac, collections.Counter())[topic(d["Title"])] += 1
        to17.setdefault(ac, collections.Counter())["cm" if d.get("QuestionToMember") == 17 else "other"] += 1
        per_year.setdefault(ac, collections.Counter())[i["inward"][:4]] += 1

# ---- whole-Assembly question titles (the 8th Assembly), if harvested ----
allp = A / "eassembly/laq_all_summaries.json"; sit_year = {}
for i in own_items.values(): sit_year.setdefault(i["detail"]["SittingId"], []).append(int(i["inward"][:4]))
sit_year = {k: round(statistics.median(v)) for k, v in sit_year.items()}
all_topics = collections.Counter(); to_cm = collections.Counter(); to_cm_topics = collections.Counter(); to_cm_recent = []; total_all = 0; by_owner = collections.Counter()
if allp.exists():
    for s, rows in json.load(open(allp, encoding="utf8"))["sittings"].items():
        for r in rows:
            m = r["AppSummary"]; total_all += 1; all_topics[topic(m.get("Title") or "")] += 1; by_owner[m["OwnerId"]] += 1
            if m["OwnerId"] not in [o for o, _ in OWNER_PAIRS]: add("assembly", None, m["OwnerId"], None, f"{m.get('QuestionNo')}", (m.get("Title") or "").strip(), "")
            if m.get("QuestionToMember") == 17:
                y = sit_year.get(int(s)); to_cm[y] += 1; to_cm_topics[topic(m.get("Title") or "")] += 1; to_cm_recent.append((int(s), m.get("QuestionNo"), (m.get("Title") or "").strip(), m["OwnerId"]))
    to_cm_recent.sort(reverse=True)

# ---- works, issues, answers from the research tables ----
d = json.loads((ROOT / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))
for c in d["constituencies"]:
    for p in c.get("projects", []): add("work", c["ac_no"], None, p["date"], p["claim_id"], p["name"], p["name"] + " " + (p.get("note") or "") + " " + p["status"], dict(cat=p["cat"], st=p["status"], src=p["src"]))
    for p in c.get("issues", []): add("issue", c["ac_no"], None, p["date"], p["claim_id"], p["title"], p["title"] + " " + p["summary"], dict(cat=p["theme"], src=p["src"]))
    for p in c.get("answers", []): add("answer", c["ac_no"], None, p["answered"], p["claim_id"], p["subject"], p["subject"] + " " + " ".join(p["points"]), dict(src=p["src"]))

# ---- headline threads for constituencies researched from the affidavit and news only (no project cards) ----
_tl = json.load(open(ROOT / "web/issues_timeline.json", encoding="utf8"))
for _ac in [k for k in _tl if int(k) not in (3, 16, 17)]:
    for t in _tl.get(_ac, []):
        if t["kind"] not in ("work", "issue") or not t["items"]: continue
        add(t["kind"], int(_ac), None, max(x["d"] for x in t["items"])[:10], "", t["topic"], t["topic"] + " " + t["basis"], dict(cat=topic(t["topic"]), st=t["status"], b=t["basis"]))

used = {n for it in items for n in it["p"]}
places = {g["n"]: dict(lat=g["lat"], lon=g["lon"], src=g["src"]) for g in gaz.values() if g["n"] in used}
stats = dict(all_topics=dict(all_topics.most_common()), to17={str(k): dict(v) for k, v in to17.items()}, topics={str(k): dict(v) for k, v in topics.items()}, per_year={str(k): dict(v) for k, v in per_year.items()}, total_all=total_all,
             to_cm=dict(total=sum(to_cm.values()), by_year={str(k): v for k, v in sorted(to_cm.items(), key=lambda kv: str(kv[0]))}, topics=dict(to_cm_topics.most_common()), recent=[dict(sitting=a, no=b, title=t, owner=o) for a, b, t, o in to_cm_recent[:8]]),
             unplaced={f"{k[0]}|{k[1]}": v for k, v in unplaced.items()}, owners=len(by_owner))
facilities = {f[0]: dict(n=f[1], kind=f[2], lat=f[3], lon=f[4], osm=f[5], note=f[6]) for f in FAC if f[3] and any(f[0] in it.get("f", []) for it in items)}
payload = dict(owners={str(a): dict(owner=int(o), name=v[1], area=v[2]) for o, v in json.load(open(pathlib.Path(__file__).resolve().parent / "owners.json", encoding="utf8")).items() for a in [v[0]]}, built=datetime.date.today().isoformat(), facilities=facilities, places=places, items=items, stats=stats,
               gazetteer="OpenStreetMap contributors (ODbL): place nodes within Goa via the Overpass API, plus individual Nominatim lookups. Base map tiles: OpenStreetMap.")
(ROOT / "web/map.js").write_text("window.GN_MAP = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf8")
print("items", len(items), "places pinned", len(places), "unplaced", sum(unplaced.values()), "all-assembly", total_all, "to CM", sum(to_cm.values()))
print(collections.Counter(n for it in items for n in it["p"]).most_common(25))
