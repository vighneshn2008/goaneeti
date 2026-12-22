---
name: audit-constituency
description: Run the full GoaNeeti evidence audit on one Goa constituency (or all in turn): election result, affidavits, assets/loans, companies, party history, relatives, Assembly questions and replies, news, issues timeline, then rebuild and verify. Use when asked to research, check, update or "run the skill on" a constituency or MLA.
---

# audit-constituency

Run this for one constituency number `AC` (from `web/data.js` directory). Do the steps in order. Every step ends with something that is written to a file and checked; nothing is "noted mentally".
Run for everyone by looping over the directory (38 constituencies; **Taleigao (12) and Ponda (21) never appear anywhere**; AC 3, 16, 17 are already fully profiled: re-run only to refresh).

## Hard rules (never break)
1. **No fabrication.** Every fact has a registered source (`src(...)` in `pipeline/build_data.py`) and a claim with an excerpt. If it is not in a source, it is not on the site; show "not yet researched" / "not found in the sources checked" (never "does not exist").
2. **Neutral.** No inferred guilt or conflict from surname, address, sector or association. Allegation ≠ fact. Keep conflicting evidence side by side. Sector overlap is worded as "a sector worth a closer look".
3. **Privacy.** Never publish private addresses, PAN, phones, emails, bank/account numbers, the name of a spouse who is NOT a public representative (show "Spouse"); a spouse who is an elected representative or holds public office is named, with the source, or minors' names.
4. **No Taleigao / Ponda.** Not in any output, including place names inside affidavits (say "a flat" instead).
5. **Permission gates.** Ask before: downloading any file (name source, files, size), making the repo public, publishing anything outward. Never use logins/CAPTCHAs (the MCA portal is NOT used; aggregators and data.gov.in only if downloadable without login). Never put the user's email in outside requests. Do not stop processes you did not start.
6. AI-written text is always labelled as AI-written, with the source PDF named, and must say it can contain errors.

## Steps
1. **Baseline** – confirm the AC in `web/data.js` directory; winner, party, margin from ECI results (`pipeline/build_data.py` source `SRC-ECI-*`). Check the MLA photo exists in `web/assets/mla/<ac>.jpg`.
2. **Affidavit** – ECI affidavit portal listing for the winner (pattern in `pipeline/affidavits.py`). *Ask permission to download the PDF.* Read the text layer (pymupdf); if scanned, view the page images. Extract: total assets, liabilities, income series, cases, profession, loans (lender, nature, amount outstanding; EMI is not declared: say so), immovable property totals, business/company interests. Put them in `CORP`, `FIN` (see AC 3/16/17 in `pipeline/build_data.py`) with page numbers and excerpt text.
3. **Companies** – for each declared company/firm: name search on public registry aggregators (ZaubaCorp search pages) and record "no matching record" or the CIN found. Directors only if a cited record lists them. Add a row to `corporate["registry"]`. (MCA bulk file at data.gov.in needs a login: not used.)
4. **Party history** – only if the person changed party: dated events, each from a source (news, Wikipedia, party). If no change is documented, store `changed=False` and show nothing.
5. **Relatives in politics** – only relationships stated in a public source (e.g. Wikipedia). Show relatives in politics only.
6. **Assembly** – for MLAs: `python pipeline/harvest_owner_laq.py <owner_id>` (questions), `pipeline/download_answers.py` (reply PDFs; *ask permission first*), `python pipeline/laq_detail.py`. For reply summaries: write batch inputs to `scratch/sumjobs`, run low-effort small-model agents, merge with `laq_detail.py` (it picks up `scratch/sumout/*.json`), and spot-check a sample against the PDFs.
7. **News** – `python pipeline/news_all.py <AC>` (headline metadata only), then `python pipeline/news_index.py`. Headlines are not claims.
8. **Issues timeline** – read the new headlines for this AC; group them into threads (issue / work / critic) in `pipeline/issue_timeline.py`. A thread's status states only what its latest headline says and its date. "No later headline found" is not "unresolved".
9. **Map facilities** – add located facilities to `pipeline/facilities.py` only with an OpenStreetMap element id; anything not found stays unpinned (shown by boundary only).
10. **Rebuild** – `python pipeline/build_data.py && python -c "import sys;sys.path.insert(0,'backend');import ingest;ingest.run()"` (or with a scratch DB if the server holds the file), `python -m pytest backend/test_backend.py -q`, `GN_DB=... python pipeline/export_static.py`, `python pipeline/map_data.py`, bump `?v=` in `web/index.html`.
11. **Verify in the browser** – open `#/rep/<ac>` tabs (overview, finances, corporate, legislative, issues, development): no console errors, no overlapping blocks, nothing banned shown.
12. **Report** – counts (claims, rejected, headlines, questions), what could not be found, open gaps. Commit in a conventional commit and push when asked.

## Output checklist (all must be true before saying "done")
- ingest: 0 rejected; tests pass; static export regenerated.
- No private spouse's name (public representatives are named), address, PAN, phone, email, account number, Taleigao/Ponda in the new data.
- Every figure on the page has an "Open" source link.
