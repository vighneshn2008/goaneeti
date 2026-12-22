"""Build web/laq_detail.json: for each question by the two researched MLAs, the question text and (where the reply PDF is archived) an extract of the published reply.
The extract is the reply's own text, trimmed; it is NOT an AI summary. Hand-written summaries exist only for the sample listed in web/data.js (constituency 'answers')."""
import json, re, html, pathlib, pymupdf
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "archive/eassembly"
def clean(t): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", (t or "").replace("</p>", " ").replace("<br>", " ")))).strip()
idx = json.load(open(A / "answers/index_all.json", encoding="utf8")) if (A / "answers/index_all.json").exists() else {}
by_app = {(v["owner"], v["app"]): (k, v) for k, v in idx.items()}
data = json.loads((ROOT / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))
curated = {a["key"] + ".pdf": a["points"] for c in data["constituencies"] for a in c.get("answers", [])}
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
                e["f"] = fn
                if fn in curated: e["s"] = curated[fn]
        out[f"{o}-{i['application_id']}"] = e
(ROOT / "web/laq_detail.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
print(len(out), "questions;", sum(1 for e in out.values() if "a" in e), "with reply text;", sum(1 for e in out.values() if e.get("sc")), "scanned;", sum(1 for e in out.values() if "s" in e), "hand-summarised")
