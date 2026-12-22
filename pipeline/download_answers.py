"""Polite, resumable download of answer PDFs for questions by MLAs 249 (Shet) and 242 (Shetye) from the Assembly's public archive."""
import json, re, time, hashlib, pathlib, urllib.request, urllib.parse, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "archive/eassembly/answers"; OUT.mkdir(parents=True, exist_ok=True)
idxp = OUT / "index_all.json"; idx = json.load(open(idxp, encoding="utf8")) if idxp.exists() else {}
todo = []
for o, name in ((249, "shet"), (242, "shetye")):
    for i in json.load(open(ROOT / f"archive/eassembly/laq_owner_{o}.json", encoding="utf8"))["items"]:
        d = i["detail"]; up = d.get("AnswerUpload") or []
        for k, u in enumerate(up[:1]):
            fn = f"{name}_{i['inward'][:10]}_{re.sub(r'[^0-9A-Za-z]', '', d['QuestionNo'])}.pdf"
            todo.append(dict(owner=o, name=name, app=i["application_id"], no=d["QuestionNo"], qtype=d.get("QuestionType"), title=d["Title"], date=i["inward"][:10], sess=d["SessionId"], uid=u["uniqueId"], fn=u["fileName"], file=fn))
print(len(todo), "files listed", flush=True); n = fail = 0
for x in todo:
    p = OUT / x["file"]
    if p.exists() and p.stat().st_size > 0:
        idx.setdefault(x["file"], dict(x, sha=hashlib.sha256(p.read_bytes()).hexdigest(), size=p.stat().st_size)); continue
    u = "https://eassemblygoa.gov.in/eAssembly3/miniofile?" + urllib.parse.urlencode(dict(Store="", Token="", UID=x["uid"], Filename=x["fn"], ApplicationSessionId=x["sess"]))
    rq = urllib.request.Request(u, headers={"User-Agent": "GoaNeetiResearch/0.1 (public-interest)", "Referer": "https://eassemblygoa.gov.in/"})
    for a in range(3):
        try:
            b = urllib.request.urlopen(rq, timeout=60).read()
            if not b.startswith(b"%PDF"): raise ValueError("not a pdf")
            p.write_bytes(b); idx[x["file"]] = dict(x, sha=hashlib.sha256(b).hexdigest(), size=len(b)); n += 1; break
        except Exception as e: time.sleep(2 + 2 * a); err = e
    else: fail += 1; print("FAIL", x["file"], err, flush=True)
    if n % 25 == 0: json.dump(idx, open(idxp, "w", encoding="utf8")); print(n, "downloaded", fail, "failed", flush=True)
    time.sleep(0.6)
json.dump(idx, open(idxp, "w", encoding="utf8")); print("DONE", n, "new,", fail, "failed,", len(idx), "indexed", flush=True)
