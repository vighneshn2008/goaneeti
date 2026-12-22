import sys, pathlib, sqlite3, pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db, ingest, app as appmod
from fastapi.testclient import TestClient

@pytest.fixture()
def client(tmp_path, monkeypatch):
    p = tmp_path / "t.db"; monkeypatch.setattr(db, "DB_PATH", p); monkeypatch.setattr(appmod, "ADMIN_TOKEN", "secret")
    ingest.run(db_path=p, verbose=False); return TestClient(appmod.app)

H = {"X-Admin-Token": "secret"}
def body(**kw):
    b = dict(claim_id="CLM-TEST-1", entity_type="constituency_mla", entity_id="AC03", attribute_name="test", original_value="x",
             verification_status="Single-source reported", evidence=[dict(source_id="SRC-GLA-252", document_location="member page")])
    b.update(kw); return b

def test_seed_has_no_rejections(tmp_path):
    con, rej = ingest.run(db_path=tmp_path / "a.db", verbose=False); assert rej == []

def test_writes_disabled_without_token(client, monkeypatch):
    monkeypatch.setattr(appmod, "ADMIN_TOKEN", None); assert client.post("/api/claims", json=body(), headers=H).status_code == 403

def test_reject_claim_without_evidence(client):
    r = client.post("/api/claims", json=body(evidence=[]), headers=H); assert r.status_code == 422 and "no evidence" in str(r.json())

def test_unverified_without_evidence_is_allowed_but_labelled(client):
    assert client.post("/api/claims", json=body(evidence=[], verification_status="Unverified"), headers=H).status_code == 200

def test_reject_unknown_source(client):
    assert client.post("/api/claims", json=body(evidence=[dict(source_id="SRC-NOPE", document_location="x")]), headers=H).status_code == 422

def test_primary_verified_needs_tier1(client):
    r = client.post("/api/claims", json=body(verification_status="Primary-source verified", evidence=[dict(source_id="SRC-WP-BICHOLIM", document_location="x")]), headers=H)
    assert r.status_code == 422 and "Tier 1" in str(r.json())

def test_multiple_source_needs_two(client):
    assert client.post("/api/claims", json=body(verification_status="Multiple-source supported"), headers=H).status_code == 422

def test_conflict_requires_alternatives(client):
    assert client.post("/api/claims", json=body(verification_status="Conflicting evidence"), headers=H).status_code == 422

def test_ai_claim_cannot_bypass_human_review(client):
    r = client.post("/api/claims", json=body(origin="ai"), headers=H); assert r.status_code == 422 and "review" in str(r.json())
    r = client.post("/api/claims", json=body(origin="ai", review_state="researcher_reviewed", reviewed_by="r1", verification_status="Primary-source verified"), headers=H)
    assert r.status_code == 422                                   # AI cannot self-upgrade to verified
    r = client.post("/api/claims", json=body(origin="ai", review_state="researcher_reviewed", reviewed_by="r1",
        evidence=[dict(source_id="SRC-GLA-252", document_location="p", evidence_excerpt="Won By : 318")]), headers=H); assert r.status_code == 200

def test_correction_preserves_history_and_audits(client):
    cid = "CLM-03-victory-margin-2022"; assert client.get(f"/api/claims/{cid}").json()["version"] == 1
    r = client.put(f"/api/claims/{cid}", json=body(claim_id=cid, attribute_name="Victory margin (2022)", original_value=319, reason="test correction", reviewed_by="rev"), headers=H)
    assert r.status_code == 200
    d = client.get(f"/api/claims/{cid}").json(); assert d["version"] == 2 and len(d["history"]) == 2 and d["history"][0]["snapshot"]["original_value"] == 318
    assert client.get("/api/audit/verify").json()["ok"]

def test_correction_requires_reviewer(client):
    cid = "CLM-03-victory-margin-2022"
    assert client.put(f"/api/claims/{cid}", json=body(claim_id=cid), headers=H).status_code == 422

def test_audit_log_and_versions_immutable(client, tmp_path):
    con = db.connect()
    with pytest.raises(sqlite3.DatabaseError): con.execute("UPDATE audit_event SET actor='x'")
    with pytest.raises(sqlite3.DatabaseError): con.execute("DELETE FROM claim_version")

def test_conflict_is_preserved_not_resolved(client):
    d = client.get("/api/claims/CLM-16-victory-margin-2022").json()
    assert d["verification_status"] == "Conflicting evidence" and {a["value"] for a in d["alternatives"]} == {3136, 3134}

def test_export_csv_and_json(client):
    assert client.get("/api/export/16.json").json()["rows"]; r = client.get("/api/export/16.csv"); assert "claim_id" in r.text.splitlines()[0]

def test_qa_has_no_error_failures(client):
    errs = [r for r in client.get("/api/qa").json()["results"] if r["severity"] == "error" and r["failed"]]; assert not errs, errs
