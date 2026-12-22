"""Write the read-only public API as static JSON/CSV files under web/api/, so the site works on GitHub Pages without a server.
Run after backend/ingest.py:  python pipeline/export_static.py"""
import sys, json, csv, io, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
import os, db, qa, app as api  # noqa: E402
if os.environ.get("GN_DB"): db.DB_PATH = pathlib.Path(os.environ["GN_DB"])  # build from a scratch database when the main one is locked by a running server
OUT = ROOT / "web" / "api"
if OUT.exists(): shutil.rmtree(OUT)
(OUT / "claims").mkdir(parents=True); (OUT / "export").mkdir()
w = lambda p, o: p.write_text(json.dumps(o, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
allc = api.claims(limit=1000)
w(OUT / "claims.json", allc)
for c in allc: w(OUT / "claims" / (c["claim_id"] + ".json"), api.claim(c["claim_id"]))
w(OUT / "qa.json", qa.run(db.connect(), False)); w(OUT / "sources.json", api.sources())
for ac in sorted({int(c["entity_id"][2:]) for c in allc if c["entity_id"].startswith("AC")}):
    try:
        j = json.loads(api.export(ac, "json").body); w(OUT / "export" / f"{ac}.json", j)
        r = api.export(ac, "csv"); (OUT / "export" / f"{ac}.csv").write_bytes(r.body)
    except Exception as e: print("skip", ac, e)
print("static API:", len(allc), "claims,", len(list(OUT.rglob('*'))), "files")
