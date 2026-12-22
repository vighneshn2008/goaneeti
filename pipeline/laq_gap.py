"""Fill the 1000-row cap of the eAssembly owner search: query the owner sitting by sitting, add questions missing from laq_owner_<id>.json (details fetched politely).
Usage: python pipeline/laq_gap.py <owner_id>   (run laq_queue.py afterwards for reply PDFs)"""
import sys, json, time, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import eassembly as e
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "archive/eassembly"
owner = int(sys.argv[1]); P = A / f"laq_owner_{owner}.json"; J = json.load(open(P, encoding="utf8")); have = {i["application_id"] for i in J["items"]}
sit = sorted(int(k) for k in json.load(open(A / "laq_all_summaries.json", encoding="utf8"))["sittings"]); added = 0
for s in sit:
    try: rows = e.post(AssemblyId=3, OwnerId=owner, SittingId=s, MaxRecords="true").get("ResponseJson") or []
    except Exception as ex: print("ERR sitting", s, ex, flush=True); continue
    for r in rows:
        if r["ApplicationId"] in have: continue
        try: d = e.detail(r["ApplicationId"]).get("ResponseJson") or {}
        except Exception as ex: print("ERR detail", r["ApplicationId"], ex, flush=True); continue
        J["items"].append(dict(summary=r["AppSummary"], application_id=r["ApplicationId"], inward=d.get("InwardDate"), detail=d.get("ApplicationData"))); have.add(r["ApplicationId"]); added += 1; time.sleep(0.4)
    time.sleep(0.4)
    if added and s % 10 == 0: json.dump(J, open(P, "w", encoding="utf8"), ensure_ascii=False)
J["retrieved"] = datetime.datetime.utcnow().isoformat() + "Z"; json.dump(J, open(P, "w", encoding="utf8"), ensure_ascii=False); print("DONE added", added, "total", len(J["items"]), flush=True)
