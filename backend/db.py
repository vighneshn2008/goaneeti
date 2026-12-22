"""SQLite implementation of the claim/evidence model (Entity -> Claim -> Evidence -> Source).
Mirrors db/schema.sql concepts; swap for PostgreSQL by changing the connection only.
Immutability: audit_event and claim_version reject UPDATE/DELETE via triggers."""
import sqlite3, pathlib, hashlib, json, datetime
ROOT = pathlib.Path(__file__).resolve().parent
DB_PATH = ROOT / "goaneeti.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS source(
  source_id TEXT PRIMARY KEY, title TEXT NOT NULL, publisher TEXT NOT NULL, url TEXT NOT NULL, tier INTEGER NOT NULL,
  category TEXT NOT NULL, published TEXT, retrieved TEXT NOT NULL, verified_on TEXT, content_hash TEXT, archive TEXT,
  method TEXT NOT NULL, reliability TEXT, reuse TEXT, locator TEXT);
CREATE TABLE IF NOT EXISTS claim(
  claim_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL, attribute_name TEXT NOT NULL,
  original_value TEXT, normalised_value TEXT, claim_description TEXT, verification_status TEXT NOT NULL,
  confidence_level TEXT, valid_from TEXT, valid_until TEXT, retrieved_at TEXT, reviewed_by TEXT, published_at TEXT,
  origin TEXT NOT NULL DEFAULT 'researcher_pipeline', review_state TEXT NOT NULL DEFAULT 'ai_extracted',
  note TEXT, alternatives TEXT, version INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS evidence(
  evidence_id INTEGER PRIMARY KEY AUTOINCREMENT, claim_id TEXT NOT NULL REFERENCES claim(claim_id),
  source_id TEXT NOT NULL REFERENCES source(source_id), document_page TEXT, document_location TEXT,
  evidence_excerpt TEXT, role TEXT NOT NULL DEFAULT 'supports');
CREATE TABLE IF NOT EXISTS claim_version(
  claim_id TEXT NOT NULL, version INTEGER NOT NULL, snapshot TEXT NOT NULL, changed_at TEXT NOT NULL,
  reason TEXT NOT NULL, reviewer TEXT NOT NULL, PRIMARY KEY(claim_id, version));
CREATE TABLE IF NOT EXISTS audit_event(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL,
  target TEXT NOT NULL, payload TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_event BEGIN SELECT RAISE(ABORT,'audit_event is immutable'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_event BEGIN SELECT RAISE(ABORT,'audit_event is immutable'); END;
CREATE TRIGGER IF NOT EXISTS ver_no_update BEFORE UPDATE ON claim_version BEGIN SELECT RAISE(ABORT,'claim_version is immutable'); END;
CREATE TRIGGER IF NOT EXISTS ver_no_delete BEFORE DELETE ON claim_version BEGIN SELECT RAISE(ABORT,'claim_version is immutable'); END;
CREATE INDEX IF NOT EXISTS ix_claim_entity ON claim(entity_id);
CREATE INDEX IF NOT EXISTS ix_evidence_claim ON evidence(claim_id);
"""

def now(): return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

def connect(path=None):
    con = sqlite3.connect(str(path or DB_PATH)); con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON"); con.executescript(SCHEMA); return con

def audit(con, actor, action, target, payload):
    prev = con.execute("SELECT hash FROM audit_event ORDER BY id DESC LIMIT 1").fetchone()
    prev = prev["hash"] if prev else "GENESIS"; ts = now(); body = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    h = hashlib.sha256("|".join([prev, ts, actor, action, target, body]).encode("utf8")).hexdigest()
    con.execute("INSERT INTO audit_event(ts,actor,action,target,payload,prev_hash,hash) VALUES(?,?,?,?,?,?,?)", (ts, actor, action, target, body, prev, h))

def verify_audit_chain(con):
    prev = "GENESIS"
    for r in con.execute("SELECT * FROM audit_event ORDER BY id"):
        h = hashlib.sha256("|".join([prev, r["ts"], r["actor"], r["action"], r["target"], r["payload"]]).encode("utf8")).hexdigest()
        if r["prev_hash"] != prev or r["hash"] != h: return dict(ok=False, broken_at=r["id"])
        prev = r["hash"]
    return dict(ok=True, events=con.execute("SELECT COUNT(*) c FROM audit_event").fetchone()["c"])
