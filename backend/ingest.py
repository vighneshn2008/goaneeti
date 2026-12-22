"""Load claims_seed.json (written by pipeline/build_data.py) into the database through the SAME validator the API uses.
Excerpts are located automatically in the archived source text; if a value cannot be found it is stored as NULL, not invented."""
import json, re, pathlib, sys, hashlib, os
import db, validation
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf8")

def html_text(b):
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", "", b.decode("utf8", "ignore")); t = re.sub(r"&nbsp;?", " ", re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)

_cache = {}
def source_text(archive):
    if not archive or archive.endswith("/"): return None
    if archive in _cache: return _cache[archive]
    p = ROOT / archive; txt = None
    if p.exists():
        if archive.endswith(".html"): txt = html_text(p.read_bytes())
        elif archive.endswith(".wikitext"): txt = re.sub(r"\s+", " ", p.read_text(encoding="utf8", errors="ignore"))
        elif archive.endswith(".pdf"):
            from pypdf import PdfReader
            txt = [(i + 1, re.sub(r"\s+", " ", pg.extract_text() or "")) for i, pg in enumerate(PdfReader(p).pages)]
        elif archive.endswith(".xlsx"):
            import openpyxl
            ws = openpyxl.load_workbook(p, data_only=True).active
            txt = " ¶ ".join(" | ".join(str(c) for c in r if c is not None) for r in ws.iter_rows(values_only=True))
    _cache[archive] = txt; return txt

def indian(n):
    s = str(n); 
    if len(s) <= 3: return s
    h, t = s[:-3], s[-3:]; parts = []
    while len(h) > 2: parts.insert(0, h[-2:]); h = h[:-2]
    if h: parts.insert(0, h)
    return ",".join(parts + [t])

def keys_for(value, attr):
    ks = []
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        ks += [indian(int(value)), f"{int(value):,}", str(int(value))]
    else:
        v = str(value)
        for n in re.findall(r"\d[\d,]{2,}", v): ks += [n, indian(int(n.replace(",", "")))]
        ks += [re.sub(r"^(Shri\.|Smt\.|Dr\.)\s*", "", x.strip()) for x in re.split(r"[:(]", v)[:2] if len(x.strip()) > 4]
        ks.append(v)
    return [k for k in dict.fromkeys(ks) if k]

ABBR = {"Independent": "IND", "Bharatiya Janata Party": "BJP"}

def excerpt(txt, value, attr, ac_hint=None):
    """returns (excerpt, page) or (None, None). For PDFs, a page only counts if it names the constituency."""
    if not txt: return None, None
    pages = txt if isinstance(txt, list) else [(None, txt)]
    ks = keys_for(value, attr)
    if isinstance(value, str) and value.strip('"') in ABBR: ks = [ABBR[value.strip('"')] + " "] + ks
    for k in ks:
        for pg, t in pages:
            if pg and ac_hint and ac_hint.lower() not in t.lower(): continue
            m = re.search(r"(?<![\d,.])" + re.escape(k.lower()) + r"(?![\d,])", t.lower()) if k[0].isdigit() else None
            i = m.start() if m else (-1 if k[0].isdigit() else t.lower().find(k.lower()))
            if i >= 0: return ("…" if i > 90 else "") + t[max(0, i - 90): i + len(k) + 90].strip() + "…", pg
    return None, None

def run(db_path=None, verbose=True):
    seed = json.load(open(ROOT / "backend/claims_seed.json", encoding="utf8"))
    if db_path is None and db.DB_PATH.exists(): db.DB_PATH.unlink()
    con = db.connect(db_path)
    for sid, s in seed["sources"].items():
        con.execute("INSERT OR REPLACE INTO source VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sid, s["title"], s["publisher"], s["url"], s["tier"], s["category"], s.get("published"), s["retrieved"], s.get("verified_on"),
             s.get("content_hash"), s.get("archive"), s["method"], s.get("reliability"), s.get("reuse"), s.get("locator")))
    rejected, n = [], 0
    for c in seed["claims"]:
        ev = []
        for sid in c["sources"]:
            s = seed["sources"].get(sid)
            val = c["original_value"]
            for alt in (c.get("alternatives") or []):      # search each source for the value *it* asserts
                if sid in alt["sources"]: val = alt["value"]
            ac_hint = {"AC03": "Bicholim", "AC16": "Maem", "AC17": "Sanquelim"}.get(c["entity_id"])
            if c.get("excerpt") and sid == (c.get("excerpt_source") or sid): ex, pg = c["excerpt"], c.get("page")
            else: ex, pg = excerpt(source_text(s["archive"]), val, c["attribute_name"], ac_hint) if s else (None, None)
            ev.append(dict(source_id=sid, document_page=str(pg) if pg else None, document_location=(s or {}).get("locator") or f"{(s or {}).get('title','')}", evidence_excerpt=ex, role="supports"))
        claim = dict(c, retrieved_at=db.now(), origin=c.get("origin", "researcher_pipeline"), review_state="researcher_reviewed", reviewed_by="pipeline-seed (pending human review)")
        errs = validation.validate_claim(con, claim, ev)
        if errs: rejected.append((c["claim_id"], errs)); continue
        con.execute("INSERT INTO claim(claim_id,entity_type,entity_id,attribute_name,original_value,normalised_value,claim_description,verification_status,confidence_level,valid_from,valid_until,retrieved_at,reviewed_by,published_at,origin,review_state,note,alternatives) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (c["claim_id"], c["entity_type"], c["entity_id"], c["attribute_name"], json.dumps(c["original_value"], ensure_ascii=False), str(c["original_value"]).replace(",", ""),
             c["claim_description"], c["verification_status"], None, c.get("valid_from"), None, db.now(), claim["reviewed_by"], db.now(), claim["origin"], "published_pending_human_review",
             c.get("note"), json.dumps(c.get("alternatives"), ensure_ascii=False) if c.get("alternatives") else None))
        for e in ev:
            con.execute("INSERT INTO evidence(claim_id,source_id,document_page,document_location,evidence_excerpt,role) VALUES(?,?,?,?,?,?)",
                        (c["claim_id"], e["source_id"], e["document_page"], e["document_location"], e["evidence_excerpt"], e["role"]))
        con.execute("INSERT INTO claim_version VALUES(?,?,?,?,?,?)", (c["claim_id"], 1, json.dumps(c, ensure_ascii=False), db.now(), "initial ingest", "pipeline-seed"))
        db.audit(con, "pipeline-seed", "claim.create", c["claim_id"], dict(status=c["verification_status"], sources=c["sources"])); n += 1
    con.commit()
    if verbose:
        print(f"ingested {n} claims; rejected {len(rejected)}")
        for cid, errs in rejected: print("  REJECTED", cid, errs)
    return con, rejected

if __name__ == "__main__": run()
