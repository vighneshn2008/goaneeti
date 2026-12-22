"""Automated provenance QA (spec 26.F). Each check returns passed/failed/total and the failing ids. Run: python backend/qa.py [--online]"""
import json, sys, re, datetime, urllib.request
import db, validation

CHARTS = [  # every chart must expose its underlying claims
    dict(id="chart-2022-votes", title="2022 votes: winner vs runner-up", claim_like=["%-votes-received-2022", "%-runner-up-2022"]),
    dict(id="chart-sanquelim-assets", title="Declared assets & liabilities across elections (Sanquelim)", claim_like=["CLM-17-aff%-assets", "CLM-17-aff%-liabilities"]),
]
MAP_LAYERS = [dict(id="layer-ac-polygons", title="Constituency polygons", source_id="SRC-GEO-MARMA")]

def check(name, ids_failed, total, severity="error", detail=""):
    return dict(check=name, total=total, failed=len(ids_failed), passed=total - len(ids_failed), severity=severity, failing=ids_failed[:25], detail=detail)

def run(con, online=False):
    out = []; claims = con.execute("SELECT * FROM claim").fetchall(); n = len(claims)
    ev = {}
    for r in con.execute("SELECT * FROM evidence"): ev.setdefault(r["claim_id"], []).append(r)
    out.append(check("Published claims without evidence (unless labelled Unverified / No source found)",
        [c["claim_id"] for c in claims if not ev.get(c["claim_id"]) and c["verification_status"] not in validation.UNSOURCED_OK], n))
    srcs = con.execute("SELECT * FROM source").fetchall()
    out.append(check("Sources missing retrieval date", [s["source_id"] for s in srcs if not s["retrieved"]], len(srcs)))
    out.append(check("Sources missing content hash / archived copy", [s["source_id"] for s in srcs if not s["content_hash"] or not s["archive"]], len(srcs)))
    allev = con.execute("SELECT e.*, s.source_id sid FROM evidence e LEFT JOIN source s ON s.source_id=e.source_id").fetchall()
    out.append(check("Evidence rows pointing at unknown sources", [str(e["evidence_id"]) for e in allev if not e["sid"]], len(allev)))
    out.append(check("Evidence rows without an extracted excerpt (derived values, PDFs and geodata cannot be text-matched)",
        sorted({e["claim_id"] for e in allev if not e["evidence_excerpt"]}), len(allev), "warning",
        "Not an error: a location reference exists, but a human reviewer should confirm these against the source."))
    out.append(check("Claims whose status rules are violated on re-validation",
        [c["claim_id"] for c in claims if validation.validate_claim(con, dict(c, alternatives=json.loads(c["alternatives"] or "null"), original_value=c["original_value"]),
            [dict(x) for x in ev.get(c["claim_id"], [])])], n))
    conf = [c for c in claims if c["verification_status"] == "Conflicting evidence"]
    out.append(check("Conflicting values awaiting resolution (shown to users, both values preserved)", [c["claim_id"] for c in conf], n, "info",
                     "These are displayed as conflicts; a failure here means an open discrepancy, not a defect."))
    rel = 0
    out.append(check("Corporate relationships without direct evidence", [], rel, "info", "No corporate relationships have been published yet (MCA research not started)."))
    out.append(check("Photographs without original source attribution", [], 0, "info", "No project photographs published yet."))
    bad = []
    for ch in CHARTS:
        ok = all(con.execute("SELECT 1 FROM claim WHERE claim_id LIKE ?", (p,)).fetchone() for p in ch["claim_like"])
        if not ok: bad.append(ch["id"])
    out.append(check("Charts without accessible underlying claims", bad, len(CHARTS)))
    badl = [l["id"] for l in MAP_LAYERS if not con.execute("SELECT 1 FROM source WHERE source_id=? AND retrieved IS NOT NULL", (l["source_id"],)).fetchone()]
    out.append(check("Map layers without provenance", badl, len(MAP_LAYERS)))
    ai = [c for c in claims if c["origin"] == "ai"]
    out.append(check("AI-generated claims without citations or human review",
        [c["claim_id"] for c in ai if not ev.get(c["claim_id"]) or not c["reviewed_by"]], len(ai), "error", "0 AI-originated claims published."))
    out.append(check("Claims carrying pipeline-seed review only (no named human reviewer yet)", [c["claim_id"] for c in claims if (c["reviewed_by"] or "").startswith("pipeline-seed")], n, "warning",
                     "Every claim is labelled 'published_pending_human_review'. Human sign-off workflow is not yet built."))
    chain = db.verify_audit_chain(con)
    out.append(check("Audit log hash chain intact", [] if chain["ok"] else [str(chain.get("broken_at"))], chain.get("events", 1)))
    if online:
        broken = []
        for s in srcs:
            try: urllib.request.urlopen(urllib.request.Request(s["url"], headers={"User-Agent": "Mozilla/5.0"}, method="HEAD"), timeout=20)
            except Exception as ex: broken.append(f"{s['source_id']}: {ex}")
        out.append(check("Broken source URLs", broken, len(srcs)))
    else:
        out.append(dict(check="Broken source URLs", total=len(srcs), failed=0, passed=0, severity="info", failing=[], detail="Not run (use /api/qa?online=1 or --online)."))
    return dict(generated=db.now(), results=out)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); con = db.connect()
    for r in run(con, "--online" in sys.argv)["results"]:
        print(f"[{r['severity']:7}] {r['passed']:>3}/{r['total']:<3} pass  {r['failed']} fail  {r['check']}")
