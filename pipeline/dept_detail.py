"""Reads minister-department reply PDFs (laq_dept.py output) into web/laq_dept_detail.json: per question title, date, reply excerpt.
Usage: python pipeline/dept_detail.py <member_code> <short_name> [<code> <name> ...]. Privacy: emails, phones scrubbed; Taleigao/Ponda removed."""
import sys, json, re, pathlib, pymupdf
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "archive/eassembly"; OUT = ROOT / "web/laq_dept_detail.json"
def scrub(t):
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[email]", t); t = re.sub(r"\b\d{10}\b", "[number]", t)
    t = re.sub(r"\S*taleigao\S*", "[place]", t, flags=re.I)
    return re.sub(r"[^.;\n]*\b(?:taleigao|taleigaon|ponda)\b[^.;\n]*", "[place]", t, flags=re.I)
out = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {}
a = sys.argv[1:]
for code, name in zip(a[::2], a[1::2]):
    J = json.load(open(A / f"laq_dept_{code}.json", encoding="utf8")); n = 0
    for i in J["items"]:
        d = i["detail"] or {}
        if not d.get("QuestionNo") or re.search(r"taleigao|taleigaon|ponda", d.get("Title") or "", re.I): continue
        fn = f"{name}_dept_{str(i['inward'])[:10]}_{re.sub(r'[^0-9A-Za-z]', '', d['QuestionNo'])}_{i['application_id']}.pdf"; p = A / "answers" / fn
        e = dict(code=int(code), no=d["QuestionNo"], ti=(d.get("Title") or "").strip().title(), d=str(i["inward"])[:10], st=d.get("SittingId"))
        if p.exists():
            try:
                t = " ".join(pg.get_text() for pg in pymupdf.open(p)); t = re.sub(r"\s+", " ", t); m = re.search(r"to be answered on \d\d/\d\d/\d{4}\.?", t)
                body = t[m.end():] if m else t
                if len(body.strip()) > 80: e["a"] = scrub(body.strip())[:1100]; n += 1
                else: e["sc"] = 1
            except Exception: pass
        out[f"{code}-{i['application_id']}"] = e
    print(code, name, len(J["items"]), "items;", n, "with reply text")
OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
