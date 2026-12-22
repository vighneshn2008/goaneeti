"""Build web/laq_detail.json: for each question by the two researched MLAs, the question text and (where the reply PDF is archived) an extract of the published reply.
The extract is the reply's own text, trimmed; it is NOT an AI summary. Hand-written summaries exist only for the sample listed in web/data.js (constituency 'answers')."""
import sys, pathlib as _pl; sys.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from scrub import scrub
import json, re, html, pathlib, pymupdf
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "archive/eassembly"
def clean(t): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", (t or "").replace("</p>", " ").replace("<br>", " ")))).strip()
idx = json.load(open(A / "answers/index_all.json", encoding="utf8")) if (A / "answers/index_all.json").exists() else {}
by_app = {(v["owner"], v["app"]): (k, v) for k, v in idx.items()}
data = json.loads((ROOT / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))
curated = {a["key"] + ".pdf": a["points"] for c in data["constituencies"] for a in c.get("answers", [])}
def gist(t):
    """First lines of the reply proper (after the department/answered-on header), cut at a sentence end. An extract, not a rewrite."""
    m = re.search(r"answered on\s+[^.]{0,40}?\d{4}", t, re.I) or re.search(r"answered on\s+\S+\s+\S+", t, re.I)
    body = t[m.end():] if m else t
    body = re.sub(r"^[\s.:;,\-]+", "", body); body = re.sub(r"\s*\(?\s*[A-Za-z]{0,3}\s*\)?\s*(Page\s*\d+.*)?$", "", body)
    body = re.sub(r"^[^A-Za-z(]*(?:Question\s+Answer\s+)?", "", body, flags=re.I)
    body = re.sub(r"^(?:Will|WILL)\b[^:]{0,160}?:\s*", "", body)
    body = re.sub(r"^By\s+(?:Shri\.?|Dr\.?|Smt\.?|Adv\.?)[^()]{0,140}?(?:Minister|Ministers)[^()]{0,90}?(?=\()", "", body, flags=re.I)
    cut = body[:520]; k = max(cut.rfind(". "), cut.rfind("; "))
    return (cut[: k + 1] if k > 200 else cut).strip()
import difflib
def toks(t): return re.findall(r"[a-z0-9]+", t.lower())
def split_parts(t):
    """Split text on (a) (b) ... markers -> [(label, text)]."""
    m = list(re.finditer(r"(?:(?<=\s)|^)\(([a-z]|[ivx]{1,4})\)\s", t))
    return [(m[i].group(1), t[m[i].end(): m[i + 1].start() if i + 1 < len(m) else len(t)].strip()) for i in range(len(m))]
def parts_of(reply, question):
    """Per sub-question: drop the words that repeat the question, keep what follows (the Government's own words)."""
    m = re.search(r"\bBy\s+(?:Shri\.?|Dr\.?|Smt\.?|Adv\.?|Shrimati)[^:]{0,200}?:\s*", reply)
    body = reply[m.end():] if m else reply
    qp = dict(split_parts(question)); out = []
    for lab, txt in split_parts(body):
        qt = toks(qp.get(lab, "")); rt = toks(txt)
        if not qt or not rt: out.append((lab, txt)); continue
        sm = difflib.SequenceMatcher(None, rt, qt, autojunk=False); mm = sm.find_longest_match(0, len(rt), 0, len(qt))
        if mm.size >= max(3, 0.5 * len(qt)):
            words = txt.split(); end_tok = mm.a + mm.size; seen = 0; cut = 0
            for i, w in enumerate(words):
                seen += len(toks(w))
                if seen >= end_tok: cut = i + 1; break
            ans = " ".join(words[cut:])
        else: ans = txt
        ans = re.sub(r"^[\s;:,.\-]*(?:Sir\s*,?\s*)?", "", ans).strip()
        out.append((lab, ans))
    return out
def annex(doc):
    res = []
    for i, pg in enumerate(doc):
        if i == 0: continue
        t = re.sub(r"\s+", " ", pg.get_text()).strip()
        if len(t) < 40: res.append(f"Page {i + 1}: scanned or image-only, text not readable"); continue
        head = re.split(r"(?i)tabled by|to be answered|to be replied", t)[0].strip()[:90]
        kind = "Note for supplementary" if re.match(r"(?i)note for supp", t) else ("Annexure" if re.search(r"(?i)annexure", t[:60]) else "Attachment")
        rows = len(re.findall(r"(?m)(?:^|\s)(\d{1,4})[\.)]?\s+[A-Z]", pg.get_text()))
        res.append(f"Page {i + 1}: {kind} - {head}" + (f"; about {rows} numbered entries" if rows > 4 else ""))
    return res[:6]
OWNER_PAIRS = [(int(o), v[0]) for o, v in json.load(open(pathlib.Path(__file__).resolve().parent / "owners.json", encoding="utf8")).items()]
out = {}
for o, ac in OWNER_PAIRS:
    for i in json.load(open(A / f"laq_owner_{o}.json", encoding="utf8"))["items"]:
        if not i.get("detail"): continue
        d = i["detail"]; e = dict(ac=ac, no=str(d["QuestionNo"]), st="Starred" if d.get("QuestionType") == 1 else "Unstarred", d=i["inward"][:10], ti=d["Title"].strip(), q=clean(d.get("QuestionText")), cm=d.get("QuestionToMember") == 17)
        hit = by_app.get((o, i["application_id"]))
        if hit:
            fn, v = hit; p = A / "answers" / fn
            if p.exists():
                t = re.sub(r"\s+", " ", " ".join(pg.get_text() for pg in pymupdf.open(p)))
                if len(t) < 80: e["sc"] = 1
                else:
                    j = t.find("ANSWER"); body = t[j + 6:] if 0 <= j < 700 else t
                    e["a"] = scrub(body.strip())[:1100]
                    e["x"] = gist(t)
                    md = re.search(r"Ministers?\s+(?:for|of|in-charge of)\s+([A-Z][A-Za-z&,\- ]{3,60}?)(?=\s*(?::|\(|\bbe\b|\bAnswer|\bQuestion|$))", t[:700]) or re.search(r"Minister\s+for\s+([A-Z][A-Za-z&\- ]{3,50})", t[:700])
                    if md: e["dp"] = re.sub(r"\s+", " ", md.group(1)).strip(" ,")
                    pg1 = re.sub(r"\s+", " ", pymupdf.open(p)[0].get_text()); ps = parts_of(pg1, e["q"])
                    if ps: e["ps"] = [[l, a[:420]] for l, a in ps]
                    an = annex(pymupdf.open(p))
                    if an: e["an"] = an; e["np"] = len(pymupdf.open(p))
                e["f"] = fn
                if fn in curated: e["s"] = curated[fn]
        out[f"{o}-{i['application_id']}"] = e
# AI-written summaries (sub-agent output), merged in when present
AI = {}
for f in sorted((ROOT / "scratch/sumout").glob("batch_*.json")):
    try: AI.update(json.load(open(f, encoding="utf8")))
    except Exception as ex: print("bad", f.name, ex)
for k, v in AI.items():
    if k in out and isinstance(v, str) and v.strip(): out[k]["ai"] = v.strip()
print(len(AI), "AI summaries merged")
for _e in out.values():
    for _k, _v in list(_e.items()):
        if isinstance(_v, str): _e[_k] = scrub(_v)
(ROOT / "web/laq_detail.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
print(len(out), "questions;", sum(1 for e in out.values() if "a" in e), "with reply text;", sum(1 for e in out.values() if e.get("sc")), "scanned;", sum(1 for e in out.values() if "s" in e), "hand-summarised")
