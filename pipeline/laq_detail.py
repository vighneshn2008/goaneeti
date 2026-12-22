"""Build web/laq_detail.json: for each question by the two researched MLAs, the question text and (where the reply PDF is archived) an extract of the published reply.
The extract is the reply's own text, trimmed; it is NOT an AI summary. Hand-written summaries exist only for the sample listed in web/data.js (constituency 'answers')."""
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
out = {}
for o, ac in ((249, 16), (242, 3)):
    for i in json.load(open(A / f"laq_owner_{o}.json", encoding="utf8"))["items"]:
        d = i["detail"]; e = dict(ac=ac, no=str(d["QuestionNo"]), st="Starred" if d.get("QuestionType") == 1 else "Unstarred", d=i["inward"][:10], ti=d["Title"].strip(), q=clean(d.get("QuestionText")), cm=d.get("QuestionToMember") == 17)
        hit = by_app.get((o, i["application_id"]))
        if hit:
            fn, v = hit; p = A / "answers" / fn
            if p.exists():
                t = re.sub(r"\s+", " ", " ".join(pg.get_text() for pg in pymupdf.open(p)))
                if len(t) < 80: e["sc"] = 1
                else:
                    j = t.find("ANSWER"); body = t[j + 6:] if 0 <= j < 700 else t
                    e["a"] = body.strip()[:1100]
                    e["x"] = gist(t)
                e["f"] = fn
                if fn in curated: e["s"] = curated[fn]
        out[f"{o}-{i['application_id']}"] = e
(ROOT / "web/laq_detail.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
print(len(out), "questions;", sum(1 for e in out.values() if "a" in e), "with reply text;", sum(1 for e in out.values() if e.get("sc")), "scanned;", sum(1 for e in out.values() if "s" in e), "hand-summarised")
