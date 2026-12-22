# GoaNeeti — pilot: Bicholim taluka (Bicholim, Maem, Sanquelim)

Run (rebuild data, load claims DB, serve API + UI at http://127.0.0.1:8765):
    pip install fastapi "uvicorn[standard]" openpyxl pypdf pytest httpx
    python pipeline/build_data.py && python backend/ingest.py
    python -m uvicorn backend.app:app --port 8765
Tests: `python -m pytest backend/test_backend.py -q` · QA: `python backend/qa.py` or http://127.0.0.1:8765/qa.html
Writes to the API are disabled unless `GN_ADMIN_TOKEN` is set.

Model: Entity -> Claim -> Evidence -> Source (backend/db.py). `backend/validation.py` rejects unsupported claims server-side;
audit_event is hash-chained and immutable; corrections create new versions, never overwrite.
Archive: `archive/` (Assembly pages, ECI Statistical Report files, MyNeta pages, Wikipedia text, GeoJSON) with SHA-256 in the registry.

Known gaps: MyNeta affidavit figures are not yet checked against original ECI affidavit PDFs; Maem margin (ECI 3,136 vs Assembly 3,134)
and Bicholim votes polled (ECI-derived 25,545 vs Assembly 25,936) are open conflicts shown to users; boundaries are unverified simplified
polygons; no human reviewer sign-off yet (every claim is "published_pending_human_review"); 37 constituencies and all other modules not started.

## Redesigned interface (Dec 2026)
`web/` is now an editorial single-page app (hash routes: `#/`, `#/explore`, `#/reps`, `#/rep/<ac>/<tab>`, `#/legislature`, `#/development`, `#/issues`, `#/corporate`, `#/news`, `#/evidence`, `#/search?q=`).
- Shows **38 of 40** constituencies; AC 12 and AC 21 are excluded in `pipeline/build_data.py` (`EXCLUDED_AC`) and appear nowhere in the data, claims or UI.
- Every figure carries a "Sources" button that opens the claim/evidence drawer (live API).
- No photographs are shown unless verified: placeholders say "Photograph unavailable — documentary records available". A licensed hero image can be added via `web/assets/hero.json` (`file`, `credit`, `license`, `url`).
- Map: real polygons for 3 constituencies only until the other boundaries are fetched.
- Rebuild after harvest: `python pipeline/build_data.py && python backend/ingest.py`.

## Policy note: AI-read claims
Figures transcribed from scanned documents by an AI model (e.g. the ECI affidavit pages) are stored with `origin="ai"`, may never carry a verified/corroborated status, must have a transcribed excerpt and page, and are shown with an "AI-read, awaiting human check" badge. The validator now accepts `review_state="published_pending_human_review"` for these (previously a reviewer was required). Reverting that line in `backend/validation.py` makes them unpublishable until a person signs them off.

## What is not in this repository
The `archive/` folder (saved news pages, ECI affidavit PDFs, Assembly answer PDFs, ADR/MyNeta pages, GeoJSON boundaries) is not committed: it holds third-party copies and is large. The scripts in `pipeline/` download it again, and every source record keeps its SHA-256 hash so a re-download can be checked. `backend/goaneeti.db` is rebuilt by `python backend/ingest.py`.

Map places come from OpenStreetMap contributors (ODbL). Base map tiles: OpenStreetMap.
