"""Questions put to one minister's departments (QuestionToMember code): details then reply PDFs. Resumable.
Usage: python pipeline/laq_dept.py <member_code> <short_name>   -> archive/eassembly/laq_dept_<code>.json and answers/<short_name>_dept_*.pdf"""
import sys, json, time, re, datetime, pathlib, urllib.request, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import eassembly as e
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "archive/eassembly"; ANS = A / "answers"
code, name = int(sys.argv[1]), sys.argv[2]; P = A / f"laq_dept_{code}.json"
def retry(f, *a, tries=6):
    for k in range(tries):
        try: return f(*a)
        except Exception: time.sleep(min(30, 3 + 3 * k))
    raise RuntimeError("failed")
S = json.load(open(A / "laq_all_summaries.json", encoding="utf8"))["sittings"]
rows = [r for v in S.values() for r in v if r["AppSummary"].get("QuestionToMember") == code]
J = json.load(open(P, encoding="utf8")) if P.exists() else dict(member_code=code, retrieved=datetime.datetime.utcnow().isoformat() + "Z", items=[])
have = {i["application_id"] for i in J["items"]}; n = 0
for r in rows:
    if r["ApplicationId"] in have: continue
    try: d = retry(lambda: e.detail(r["ApplicationId"]).get("ResponseJson") or {})
    except Exception: continue
    J["items"].append(dict(summary=r["AppSummary"], application_id=r["ApplicationId"], inward=d.get("InwardDate"), detail=d.get("ApplicationData"))); n += 1; time.sleep(0.4)
    if n % 50 == 0: json.dump(J, open(P, "w", encoding="utf8"), ensure_ascii=False); print("detail", n, len(rows), flush=True)
json.dump(J, open(P, "w", encoding="utf8"), ensure_ascii=False); print("details done", len(J["items"]), flush=True)
k = 0
for i in J["items"]:
    d = i["detail"] or {}; up = d.get("AnswerUpload") or []
    if not up or not d.get("QuestionNo"): continue
    fn = f"{name}_dept_{str(i['inward'])[:10]}_{re.sub(r'[^0-9A-Za-z]', '', d['QuestionNo'])}_{i['application_id']}.pdf"; p = ANS / fn
    if p.exists() and p.stat().st_size > 0: continue
    u = up[0]; url = "https://eassemblygoa.gov.in/eAssembly3/miniofile?" + urllib.parse.urlencode(dict(Store="", Token="", UID=u["uniqueId"], Filename=u["fileName"], ApplicationSessionId=d["SessionId"]))
    def dl():
        b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GoaNeetiResearch/0.1 (public-interest)", "Referer": "https://eassemblygoa.gov.in/"}), timeout=60).read()
        if not b.startswith(b"%PDF"): raise ValueError("not a pdf")
        return b
    try: b = retry(dl, tries=3)
    except Exception: continue
    p.write_bytes(b); k += 1; time.sleep(0.5)
    if k % 50 == 0: print("pdf", k, flush=True)
print("DONE", k, flush=True)
