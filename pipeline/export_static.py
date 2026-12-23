"""Write the read-only public API as static JSON/CSV files under web/api/, so the site works on GitHub Pages without a server.
Run after backend/ingest.py:  python pipeline/export_static.py"""
import sys, json, csv, io, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
import os, db, qa, app as api  # noqa: E402
sys.path.insert(0, str(ROOT / "pipeline")); from scrub import scrub
if os.environ.get("GN_DB"): db.DB_PATH = pathlib.Path(os.environ["GN_DB"])  # build from a scratch database when the main one is locked by a running server
OUT = ROOT / "web" / "api"
if OUT.exists(): shutil.rmtree(OUT)
(OUT / "claims").mkdir(parents=True); (OUT / "export").mkdir()
def _sc(o):
    if isinstance(o, dict): return {k: (scrub(v) if "excerpt" in k and isinstance(v, str) else _sc(v)) for k, v in o.items()}
    if isinstance(o, list): return [_sc(x) for x in o]
    return o
w = lambda p, o: p.write_text(json.dumps(_sc(o), ensure_ascii=False, separators=(",", ":")), encoding="utf8")
def _csv(b):
    rows = list(csv.reader(io.StringIO(b.decode("utf-8-sig"))))
    if rows:
        ix = [i for i, h in enumerate(rows[0]) if "excerpt" in h.lower()]
        for r in rows[1:]:
            for i in ix:
                if i < len(r): r[i] = scrub(r[i])
    o = io.StringIO(); csv.writer(o).writerows(rows); return o.getvalue().encode("utf8")
allc = api.claims(limit=100000)
w(OUT / "claims.json", allc)
for c in allc: w(OUT / "claims" / (c["claim_id"] + ".json"), api.claim(c["claim_id"]))
w(OUT / "qa.json", qa.run(db.connect(), False)); w(OUT / "sources.json", api.sources())
for ac in sorted({int(c["entity_id"][2:]) for c in allc if c["entity_id"].startswith("AC")}):
    try:
        j = json.loads(api.export(ac, "json").body); w(OUT / "export" / f"{ac}.json", j)
        r = api.export(ac, "csv"); (OUT / "export" / f"{ac}.csv").write_bytes(_csv(r.body))
    except Exception as e: print("skip", ac, e)
print("static API:", len(allc), "claims,", len(list(OUT.rglob('*'))), "files")
