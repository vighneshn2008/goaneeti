"""Resumable, crash-tolerant harvest for one MLA: question details (laq_owner_<owner>.json) then reply PDFs (answers/<name>_*.pdf).
Usage: python pipeline/laq_queue.py <owner_id> <short_name>.  Polite (0.5 s gaps), checkpoints every 20 items, retries through network drops."""
import sys, json, time, re, hashlib, datetime, pathlib, urllib.request, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import eassembly as e
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "archive/eassembly"; ANS = A / "answers"; ANS.mkdir(exist_ok=True)
owner, name = int(sys.argv[1]), sys.argv[2]; P = A / f"laq_owner_{owner}.json"
def retry(f, *a, tries=40):
    for k in range(tries):
        try: return f(*a)
        except Exception as ex: time.sleep(min(60, 3 + 3 * k))
    raise RuntimeError("network down")
J = json.load(open(P, encoding="utf8")) if P.exists() else dict(owner_id=owner, assembly_id=3, retrieved=datetime.datetime.utcnow().isoformat() + "Z", items=[])
if J["items"] and all(i.get("detail") for i in J["items"]): pass
else:
    rows = retry(lambda: e.post(AssemblyId=3, OwnerId=owner, MaxRecords="true").get("ResponseJson") or [])
    have = {i["application_id"]: i for i in J["items"] if i.get("detail")}; out = []
    for n, r in enumerate(rows):
        if r["ApplicationId"] in have: out.append(have[r["ApplicationId"]]); continue
        d = retry(lambda: e.detail(r["ApplicationId"]).get("ResponseJson") or {})
        out.append(dict(summary=r["AppSummary"], application_id=r["ApplicationId"], inward=d.get("InwardDate"), detail=d.get("ApplicationData"))); time.sleep(0.4)
        if n % 20 == 0: J["items"] = out + [dict(summary=x["AppSummary"], application_id=x["ApplicationId"], inward=str(x["AppSummary"].get("SittingId")), detail=None) for x in rows[n + 1:]]; json.dump(J, open(P, "w", encoding="utf8"), ensure_ascii=False); print("detail", n, len(rows), flush=True)
    J["items"] = out; J["retrieved"] = datetime.datetime.utcnow().isoformat() + "Z"; json.dump(J, open(P, "w", encoding="utf8"), ensure_ascii=False)
import os
if os.environ.get("LAQ_NOPDF"): print("DETAILS DONE", len(J["items"]), flush=True); sys.exit(0)   # light tier: question details only, no reply PDFs
idxp = ANS / "index_all.json"; idx = json.load(open(idxp, encoding="utf8")) if idxp.exists() else {}; n = fail = 0
for i in J["items"]:
    d = i["detail"] or {}; up = d.get("AnswerUpload") or []
    if not up: continue
    u = up[0]; fn = f"{name}_{str(i['inward'])[:10]}_{re.sub(r'[^0-9A-Za-z]', '', d['QuestionNo'])}.pdf"; p = ANS / fn
    if p.exists() and p.stat().st_size > 0:
        idx.setdefault(fn, dict(owner=owner, name=name, app=i["application_id"], no=d["QuestionNo"], qtype=d.get("QuestionType"), title=d["Title"], date=str(i["inward"])[:10], sess=d["SessionId"], uid=u["uniqueId"], fn=u["fileName"], file=fn, sha=hashlib.sha256(p.read_bytes()).hexdigest(), size=p.stat().st_size)); continue
    url = "https://eassemblygoa.gov.in/eAssembly3/miniofile?" + urllib.parse.urlencode(dict(Store="", Token="", UID=u["uniqueId"], Filename=u["fileName"], ApplicationSessionId=d["SessionId"]))
    def dl():
        b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GoaNeetiResearch/0.1 (public-interest)", "Referer": "https://eassemblygoa.gov.in/"}), timeout=60).read()
        if not b.startswith(b"%PDF"): raise ValueError("not a pdf")
        return b
    try: b = retry(dl, tries=3)
    except Exception: fail += 1; continue
    p.write_bytes(b); idx[fn] = dict(owner=owner, name=name, app=i["application_id"], no=d["QuestionNo"], qtype=d.get("QuestionType"), title=d["Title"], date=str(i["inward"])[:10], sess=d["SessionId"], uid=u["uniqueId"], fn=u["fileName"], file=fn, sha=hashlib.sha256(b).hexdigest(), size=len(b)); n += 1
    if n % 20 == 0: json.dump(idx, open(idxp, "w", encoding="utf8")); print("pdf", n, flush=True)
    time.sleep(0.5)
json.dump(idx, open(idxp, "w", encoding="utf8")); print("DONE", n, "new", fail, "failed", flush=True)
