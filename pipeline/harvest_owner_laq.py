import sys, json, time, hashlib, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import eassembly as e
OUT = e.OUT
for owner in tuple(int(a) for a in sys.argv[1:]) or (249, 242, 17):
    rows = e.post(AssemblyId=3, OwnerId=owner, MaxRecords="true").get("ResponseJson") or []
    print(owner, len(rows), flush=True); out = []
    for r in rows:
        d = e.detail(r["ApplicationId"]).get("ResponseJson") or {}
        out.append(dict(summary=r["AppSummary"], application_id=r["ApplicationId"], inward=d.get("InwardDate"), detail=d.get("ApplicationData")))
        time.sleep(0.35)
    b = json.dumps(dict(owner_id=owner, assembly_id=3, retrieved=datetime.datetime.utcnow().isoformat() + "Z", items=out), ensure_ascii=False)
    (OUT / f"laq_owner_{owner}.json").write_text(b, encoding="utf8"); print("saved", owner, len(out), flush=True)
