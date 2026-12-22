"""GoaNeeti API. Run: uvicorn backend.app:app --port 8765  (also serves the web/ front end)."""
import os, json, csv, io, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fastapi import FastAPI, HTTPException, Header, Query
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
import db, validation, qa

ROOT = pathlib.Path(__file__).resolve().parent.parent
app = FastAPI(title="GoaNeeti Public Data API", version="0.2", description="Every record is a Claim backed by Evidence from a registered Source.")
ADMIN_TOKEN = os.environ.get("GN_ADMIN_TOKEN")  # writes are disabled unless set

def con(): return db.connect()

def claim_out(c, evs):
    d = dict(c); d["original_value"] = json.loads(d["original_value"]) if d["original_value"] else None
    d["alternatives"] = json.loads(d["alternatives"]) if d.get("alternatives") else None
    d["evidence"] = [dict(e) for e in evs]; return d

class EvidenceIn(BaseModel):
    source_id: str; document_page: Optional[str] = None; document_location: Optional[str] = None; evidence_excerpt: Optional[str] = None
class ClaimIn(BaseModel):
    claim_id: str; entity_type: str; entity_id: str; attribute_name: str; original_value: object = None; claim_description: Optional[str] = None
    verification_status: str; valid_from: Optional[str] = None; valid_until: Optional[str] = None; origin: str = "researcher"
    review_state: str = "ai_extracted"; reviewed_by: Optional[str] = None; note: Optional[str] = None; alternatives: Optional[list] = None
    evidence: List[EvidenceIn] = []
    reason: str = "new claim"

def require_admin(tok):
    if not ADMIN_TOKEN: raise HTTPException(403, "write API disabled: set GN_ADMIN_TOKEN")
    if tok != ADMIN_TOKEN: raise HTTPException(401, "bad admin token")

@app.get("/api/claims")
def claims(entity_id: Optional[str] = None, status: Optional[str] = None, q: Optional[str] = None, limit: int = Query(200, le=1000)):
    c = con(); sql, a = "SELECT * FROM claim WHERE 1=1", []
    if entity_id: sql += " AND entity_id=?"; a.append(entity_id)
    if status: sql += " AND verification_status=?"; a.append(status)
    if q: sql += " AND (attribute_name LIKE ? OR original_value LIKE ?)"; a += [f"%{q}%"] * 2
    rows = c.execute(sql + " ORDER BY claim_id LIMIT ?", a + [limit]).fetchall()
    return [claim_out(r, c.execute("SELECT * FROM evidence WHERE claim_id=?", (r["claim_id"],)).fetchall()) for r in rows]

@app.get("/api/claims/{claim_id}")
def claim(claim_id: str):
    c = con(); r = c.execute("SELECT * FROM claim WHERE claim_id=?", (claim_id,)).fetchone()
    if not r: raise HTTPException(404, "unknown claim")
    d = claim_out(r, c.execute("SELECT e.*, s.title, s.publisher, s.url, s.tier, s.retrieved, s.content_hash, s.verified_on, s.reliability FROM evidence e JOIN source s USING(source_id) WHERE claim_id=?", (claim_id,)).fetchall())
    d["history"] = [dict(h, snapshot=json.loads(h["snapshot"])) for h in c.execute("SELECT * FROM claim_version WHERE claim_id=? ORDER BY version", (claim_id,))]
    return d

@app.get("/api/sources")
def sources(): return [dict(r) for r in con().execute("SELECT * FROM source ORDER BY tier, source_id")]

@app.post("/api/claims")
def create_claim(body: ClaimIn, x_admin_token: Optional[str] = Header(None)):
    require_admin(x_admin_token); c = con()
    if c.execute("SELECT 1 FROM claim WHERE claim_id=?", (body.claim_id,)).fetchone(): raise HTTPException(409, "claim exists; use PUT to correct (history is preserved)")
    cl = body.dict(); ev = [e.dict() for e in body.evidence]; errs = validation.validate_claim(c, cl, ev)
    if errs:
        db.audit(c, "api", "claim.rejected", body.claim_id, dict(errors=errs)); c.commit(); raise HTTPException(422, dict(errors=errs))
    _store(c, cl, ev, 1, body.reason, body.reviewed_by or "api"); c.commit(); return dict(ok=True, claim_id=body.claim_id)

@app.put("/api/claims/{claim_id}")
def correct_claim(claim_id: str, body: ClaimIn, x_admin_token: Optional[str] = Header(None)):
    require_admin(x_admin_token); c = con(); old = c.execute("SELECT * FROM claim WHERE claim_id=?", (claim_id,)).fetchone()
    if not old: raise HTTPException(404, "unknown claim")
    if not body.reviewed_by: raise HTTPException(422, dict(errors=["corrections require reviewed_by"]))
    cl = body.dict(); cl["claim_id"] = claim_id; ev = [e.dict() for e in body.evidence]; errs = validation.validate_claim(c, cl, ev)
    if errs:
        db.audit(c, body.reviewed_by, "claim.correction_rejected", claim_id, dict(errors=errs)); c.commit(); raise HTTPException(422, dict(errors=errs))
    c.execute("DELETE FROM evidence WHERE claim_id=?", (claim_id,)); c.execute("DELETE FROM claim WHERE claim_id=?", (claim_id,))
    _store(c, cl, ev, old["version"] + 1, body.reason, body.reviewed_by)
    db.audit(c, body.reviewed_by, "claim.correct", claim_id, dict(old_value=old["original_value"], new_value=body.original_value, reason=body.reason)); c.commit()
    return dict(ok=True, version=old["version"] + 1)

def _store(c, cl, ev, version, reason, reviewer):
    c.execute("INSERT INTO claim(claim_id,entity_type,entity_id,attribute_name,original_value,normalised_value,claim_description,verification_status,valid_from,valid_until,retrieved_at,reviewed_by,published_at,origin,review_state,note,alternatives,version) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (cl["claim_id"], cl["entity_type"], cl["entity_id"], cl["attribute_name"], json.dumps(cl.get("original_value"), ensure_ascii=False), str(cl.get("original_value")),
         cl.get("claim_description"), cl["verification_status"], cl.get("valid_from"), cl.get("valid_until"), db.now(), cl.get("reviewed_by"), db.now(), cl.get("origin"), cl.get("review_state"),
         cl.get("note"), json.dumps(cl.get("alternatives")) if cl.get("alternatives") else None, version))
    for e in ev: c.execute("INSERT INTO evidence(claim_id,source_id,document_page,document_location,evidence_excerpt) VALUES(?,?,?,?,?)", (cl["claim_id"], e["source_id"], e.get("document_page"), e.get("document_location"), e.get("evidence_excerpt")))
    c.execute("INSERT INTO claim_version VALUES(?,?,?,?,?,?)", (cl["claim_id"], version, json.dumps(cl, ensure_ascii=False, default=str), db.now(), reason, reviewer))
    db.audit(c, reviewer, "claim.create" if version == 1 else "claim.version", cl["claim_id"], dict(status=cl["verification_status"], version=version))

@app.get("/api/qa")
def qa_report(online: bool = False): return qa.run(con(), online)

@app.get("/api/audit/verify")
def audit_verify(): return db.verify_audit_chain(con())

@app.get("/api/export/{ac_no}.{fmt}")
def export(ac_no: int, fmt: str):
    c = con(); eid = f"AC{ac_no:02d}"; rows = c.execute("SELECT * FROM claim WHERE entity_id=? ORDER BY claim_id", (eid,)).fetchall()
    if not rows: raise HTTPException(404, "no claims for that constituency")
    flat = []
    for r in rows:
        evs = c.execute("SELECT e.*, s.title, s.url, s.retrieved, s.tier FROM evidence e JOIN source s USING(source_id) WHERE claim_id=?", (r["claim_id"],)).fetchall()
        hist = c.execute("SELECT version, changed_at, reason, reviewer FROM claim_version WHERE claim_id=?", (r["claim_id"],)).fetchall()
        for e in evs or [None]:
            flat.append(dict(claim_id=r["claim_id"], attribute=r["attribute_name"], displayed_value=json.loads(r["original_value"]) if r["original_value"] else None,
                verification_status=r["verification_status"], alternatives=json.loads(r["alternatives"]) if r["alternatives"] else None, note=r["note"], valid_from=r["valid_from"],
                source_id=e and e["source_id"], source_title=e and e["title"], source_url=e and e["url"], source_tier=e and e["tier"], source_retrieved=e and e["retrieved"],
                evidence_location=e and e["document_location"], evidence_excerpt=e and e["evidence_excerpt"], modification_history="; ".join(f"v{h['version']} {h['changed_at']} {h['reason']} ({h['reviewer']})" for h in hist)))
    if fmt == "json": return JSONResponse(dict(constituency=eid, exported=db.now(), note="Source-linked evidence export", rows=flat))
    if fmt == "csv":
        buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=list(flat[0].keys())); w.writeheader()
        for f in flat: w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in f.items()})
        return Response(buf.getvalue(), media_type="text/csv", headers={"Content-Disposition": f"attachment; filename=goaneeti_{eid}_evidence.csv"})
    raise HTTPException(400, "fmt must be json or csv")

app.mount("/", StaticFiles(directory=str(ROOT / "web"), html=True), name="web")
