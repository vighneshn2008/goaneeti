"""Harvest question summaries (titles, owner, minister addressed) for the whole 8th Assembly from the public archive search; 0.5 s between calls."""
import sys, json, time, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import eassembly as E
OUT = E.OUT / "laq_all_summaries.json"; res = {}
for s in range(170, 305):
    try: r = E.post(AssemblyId=3, SittingId=s)
    except Exception as e: print(s, "ERR", e, flush=True); continue
    rows = r.get("ResponseJson") or []
    if rows: res[s] = rows
    print(s, len(rows), flush=True); time.sleep(0.5)
OUT.write_text(json.dumps(dict(retrieved=datetime.datetime.utcnow().isoformat() + "Z", assembly_id=3, sittings=res), ensure_ascii=False), encoding="utf8")
print("DONE", sum(len(v) for v in res.values()), "questions in", len(res), "sittings", flush=True)
