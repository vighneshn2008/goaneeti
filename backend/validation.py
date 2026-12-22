"""Server-side publication rules. Frontend checks are NOT relied upon."""
import datetime
STATUSES = ["Primary-source verified", "Independently corroborated", "Multiple-source supported", "Single-source reported",
            "Partially verified", "Conflicting evidence", "Unverified", "No source found"]
UNSOURCED_OK = {"Unverified", "No source found"}   # explicit non-verified labels may exist without evidence
STRONG = {"Primary-source verified", "Independently corroborated", "Multiple-source supported"}

def validate_claim(con, claim, evidence):
    """claim: dict, evidence: list of dicts(source_id, document_location, evidence_excerpt). Returns list of error strings."""
    e = []
    st = claim.get("verification_status")
    if st not in STATUSES: e.append(f"invalid verification_status {st!r}")
    for k in ("claim_id", "entity_type", "entity_id", "attribute_name"):
        if not claim.get(k): e.append(f"missing {k}")
    if claim.get("original_value") in (None, "") and st not in UNSOURCED_OK: e.append("missing original_value")
    vf, vu = claim.get("valid_from"), claim.get("valid_until")
    if vf and vu and vf > vu: e.append("valid_from is after valid_until")
    if not evidence and st not in UNSOURCED_OK:
        e.append("claim has no evidence; label it Unverified or No source found, or attach evidence")
    srcs = []
    today = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    for ev in evidence:
        s = con.execute("SELECT * FROM source WHERE source_id=?", (ev.get("source_id"),)).fetchone()
        if not s: e.append(f"unknown source_id {ev.get('source_id')!r}"); continue
        srcs.append(s)
        if not s["retrieved"]: e.append(f"source {s['source_id']} lacks retrieval date")
        elif s["retrieved"] > today: e.append(f"source {s['source_id']} retrieval date is in the future")
        if s["published"] and s["published"] > today[:10]: e.append(f"source {s['source_id']} publication date is in the future")
        if not (ev.get("document_location") or ev.get("evidence_excerpt") or ev.get("document_page")):
            e.append(f"evidence from {s['source_id']} has no excerpt, page or location reference")
    if st == "Primary-source verified" and not any(s["tier"] == 1 for s in srcs): e.append("'Primary-source verified' requires a Tier 1 source")
    if st in ("Multiple-source supported", "Independently corroborated") and len({s["source_id"] for s in srcs}) < 2:
        e.append(f"{st!r} requires at least two distinct sources")
    if st == "Conflicting evidence" and len(claim.get("alternatives") or []) < 2: e.append("'Conflicting evidence' must preserve at least two alternative values")
    if claim.get("origin") == "ai":
        if st in STRONG: e.append("AI-originated claims cannot carry a verified/corroborated status")
        # AI-read claims may be shown only while visibly flagged: either researcher-reviewed, or explicitly 'published_pending_human_review'
        # (never with a verified/corroborated status, which is blocked above). Policy decision recorded in README.
        if claim.get("review_state") not in ("researcher_reviewed", "published_pending_human_review") or not claim.get("reviewed_by"):
            e.append("AI-originated claims cannot be published without a review state and a named reviewer or an explicit pending-review flag")
        if not any(ev.get("evidence_excerpt") for ev in evidence): e.append("AI-originated claims require a cited evidence excerpt")
    return e
