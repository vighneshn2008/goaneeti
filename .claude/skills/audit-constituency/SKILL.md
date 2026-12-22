---
name: audit-constituency
description: Run the full GoaNeeti evidence audit on one Goa constituency (or all in turn): election result, affidavits, assets/loans, companies, party history, relatives, Assembly questions and replies, news, issues timeline, then rebuild and verify. Use when asked to research, check, update or "run the skill on" a constituency or MLA.
---

# audit-constituency

Run this for one constituency number `AC` (from `web/data.js` directory). Do ALL the steps below for ONE constituency, in one pass, before touching the next. Never stop to ask "shall I continue": the user has said to do everything, constituency after constituency, in alphabetical order. A constituency is finished only when `python pipeline/check_constituency.py <ac>` prints PASS and the browser check is done. Every step ends with something that is written to a file and checked; nothing is "noted mentally".
Run for everyone by looping over the directory (38 constituencies; **Taleigao (12) and Ponda (21) never appear anywhere**; AC 3, 16, 17 are already fully profiled: re-run only to refresh).

## Hard rules (never break)
1. **No fabrication.** Every fact has a registered source (`src(...)` in `pipeline/build_data.py`) and a claim with an excerpt. If it is not in a source, it is not on the site; show "not yet researched" / "not found in the sources checked" (never "does not exist").
2. **Neutral.** No inferred guilt or conflict from surname, address, sector or association. Allegation ≠ fact. Keep conflicting evidence side by side. Sector overlap is worded as "a sector worth a closer look".
3. **Privacy.** Never publish private addresses, PAN, phones, emails, bank/account numbers, the name of a spouse who is NOT a public representative (show "Spouse"); a spouse who is an elected representative or holds public office is named, with the source, or minors' names.
4. **No Taleigao / Ponda.** Not in any output, including place names inside affidavits (say "a flat" instead).
5. **Permission gates.** Ask before: downloading any file (name source, files, size), making the repo public, publishing anything outward. Never use logins/CAPTCHAs (the MCA portal is NOT used; aggregators and data.gov.in only if downloadable without login). Never put the user's email in outside requests. Do not stop processes you did not start.
6. AI-written text is always labelled as AI-written, with the source PDF named, and must say it can contain errors.

## Profile completeness rules (same for every constituency, Bicholim is the reference layout)
Every researched profile has the same eight tabs in the same order (Overview, Development, Legislative, Finances, Corporate, Issues, Opposition, Evidence). For each block below decide ONE of three states and apply it; never skip a block silently.
- **Applicable and researched** -> show it, in the same position and form as Bicholim.
- **Applicable but not yet researched** -> show the block's heading with one line "not yet researched" and list it under Research completeness on the Evidence tab.
- **Not applicable** (e.g. a minister tables no questions; no party change; no relatives in politics; no government contracts declared is still shown as "None") -> do NOT show the block or its heading. Never show an empty card.

| Tab | Blocks (in order) | Notes |
|---|---|---|
| Overview | At a glance (work, assembly, news + credit/opposition columns); tiles: 2022 election, wealth, liabilities, income, cases, party changes (only if any), relatives in politics (only if any) | No MLA/party table: the header already shows it |
| Development | news works thread; sourced projects; questions on development; map of works | Map and projects only if at least one sourced, placed item exists |
| Legislative | questions tabled (MLAs) or questions put to his departments (ministers/CM); by year; topics; recent; committees | Ministers and the CM: "questions put to" them (archive `QuestionToMember` code; titles only unless replies are read; say if the code match is approximate). Built from `laq_all_summaries.json` in `build_data.py` (`DEPTQ`) |
| Ministry (only for a minister, the CM or a corporation head; otherwise no tab) | office and portfolios; per portfolio: one sentence combining work reported and opposition reported, then threads of statewide works/decisions (kind `ministry`, summary `msum` in `issue_timeline.py`); questions put to the department; replies once read | Other tabs show constituency-area matters only. Replies need permission to download |
| Finances | tiles; wealth/liabilities/cases across elections (2012, 2017, 2022 where they exist); assets table; loans and liabilities; property | Earlier years from MyNeta are labelled as ADR sums |
| Corporate | tiles; network graph; sectors worth a closer look; other interests; relatives and co-directors; registry status | Graph from affidavit shares and loan tables; wording must say whether a registry check was done |
| Issues | year-by-year issue threads; where each stands; works; criticism; X accounts | Statuses only from the latest headline |
| Opposition | opposition reported (threads) + headline list | Allegations are allegations |
| Evidence | claims table; research completeness | Completeness lists every block above |

Per-constituency checklist (copy into the report): [ ] result + margin [ ] affidavit 2022 (+2017/2012 if contested) [ ] loans/lenders [ ] companies and graph [ ] party history [ ] relatives in politics (public office named) [ ] Assembly questions (tabled or addressed) [ ] news headlines merged [ ] issue threads [ ] X account [ ] completeness list [ ] browser pass of all 8 tabs. An item that is not applicable is marked N/A in the report and hidden on the page.

## Definition of done (a constituency is NOT complete until every line is true)
Run `python pipeline/check_constituency.py <ac>` — it must print PASS. Then do the browser check (step 13). Items the gate cannot see are listed here and must be done by hand:
1. **Result**: 2022 candidates, votes, margin from the ECI detailed results (claims per candidate + margin).
2. **Affidavit** (2022, ECI portal PDF; read every page, not only the abstract): all rows with page references: cases and convictions (with **case types under the count**, e.g. forged document / unlawful assembly; use `case_types` for AI-read affidavits, `case_detail.types` for MyNeta), profession, income by year (self, spouse), movable and immovable totals (check against MyNeta totals), liabilities, bank loans, unsecured loans, shares/firms named anywhere in the annexures (`shares`, `extra_entities`), debtors, contracts, and **education** (card on the Overview tab). Mind number formats (₹ 3,14,43,880 is 3.14 crore). Private data stays out.
3. **Earlier affidavits** (2017, 2012): look them up (MyNeta `candidate.php` pages for earlier years, ADR links) and show wealth / liabilities / cases across elections; list what could not be found.
4. **Party history** (dated events with sources, also the party posts held) and **relatives in politics** (public representatives only, named; private spouse stays "Spouse").
5. **Assembly questions**: find the OwnerId from question titles, then `python pipeline/laq_queue.py <owner> <shortname>` (resumable; run in the background and monitor with `tail`, never block on it; it survives network drops) to get question text AND the reply PDFs; then `python pipeline/laq_detail.py` (reads the replies; add the owner to its loop) and `python pipeline/map_data.py` (add the owner). The Legislative tab must show the question browser with replies, not only titles. The owner search is capped at 1000 rows; fetch the rest from `laq_all_summaries.json` by ApplicationId.
6. **News**: `python pipeline/bing_ac.py <ac> "<constituency>" "<MLA name>"` and `python pipeline/harvest_wpyears.py <ac>`, then `python pipeline/news_index.py`. Read ALL headlines since the 2022 result.
7. **Issue threads** in `pipeline/issue_timeline.py`: at least 8 real threads: problems (kind issue), works (kind work) and criticism both ways (kind critic). **Credit and opposition must be balanced**: split works into one thread per project/scheme using the `SPLIT` table (the credit side needs >= 4 threads and must be within 4 of the problems side); never invent a thread to balance. Status text must match the LATEST headline's date; check by printing the last two items of each thread.
8. **Map**: threads become map zones automatically (`map_data.py` loop for the AC); add exact pins only with an OpenStreetMap id. The Development page and the Problems page pick the AC up through `issues_timeline.json`; add the name to the `names` map in `devNews` of `web/app.js`.
9. **Corporate**: shares / firms / lenders / annexure entities in the Corporate tab and the network graph; registry check stays "not done" (the MCA lookup needs a CAPTCHA, which is never solved; ZaubaCorp blocks automated access). Offer the user the option to solve the CAPTCHA in the browser pane.
10. **Cards**: criminal cases card (count AND types underneath, also for earlier elections), education card, wealth, liabilities, income, party changes, relatives.
11. **Completeness list** (Evidence tab) says Researched for everything done; only registry, earlier-affidavit gaps and projects may stay open, each with a reason.
12. **Site-wide update**: counts and lists on Home, Explore, Reps, Legislature, Development, Problems, Issues, Corporate, News, Evidence; `?v=` bump; no placeholders; no Taleigao/Ponda.
13. **Browser check** at desktop and 375 px: all eight tabs, Home, Reps, Development tabs, Problems filter: no console errors, no `undefined`/`NaN`, no overflow.
14. **Commit and push** (`feat: <Name> (AC n) full profile ...` with the Co-Authored-By line), then report counts and the honest list of gaps. Then go straight to the next constituency.

## Working rules that stop the recurring misses
- Start slow downloads FIRST (laq_queue, news harvests) and do the affidavit reading while they run. Never `sleep`-wait on a crashed job: check the log first.
- A harvest that only saves at the end is a risk: use the resumable scripts.
- If a PDF is scanned (no text layer): render with `python pipeline/aff_sheets.py <pdf> <name>`, read the contact sheets, then read the key pages one by one (income p.2, movable, immovable, liabilities, abstract, annexures).
- Always compare the abstract with the detailed pages and with MyNeta totals; record the reconciliation in `notes`.
- The user's standing instructions override the old habit of asking: do not end a turn with "shall I continue?" while constituencies remain.


## Extras the first three full profiles (Bicholim, Maem, Sanquelim) have: every new constituency must match or state why not
- **Original ECI affidavit block with alternatives**: where two sources disagree on a figure, show both side by side ("Conflicting evidence"), never pick one silently.
- **Committee memberships** (Assembly member page) on the Legislative tab; "not researched" if not collected.
- **Previous elections** (prior MLA, 2017/2012 results, wealth/liability/case trend across elections).
- **All candidates** of the 2022 result with party and votes, and the margin claim.
- **Curated reply summaries** (AI-written, labelled as AI, source PDF named, "can contain errors") for a sample of the most important replies, plus the department the reply names; start from the extract in `laq_detail.json`.
- **"What he asks about, in brief"** summary (volume, subjects, departments asked, years) via `askSummary`; the question browser with search and topic filter; the question map layer.
- **Sourced projects** (`projects` with source, status, MLA role, photo only if verified) — if none, state "none documented yet".
- **Issues recorded with sources** plus the year-by-year issue timeline and "where each issue stands".
- **Credit and opposition** columns on the Overview "at a glance" (equal counts shown; the rest under "more").
- **Corporate**: sectors worth a closer look (neutral wording), network graph, relatives and co-directors, registry row (status shown honestly as not done).
- **X (Twitter) accounts** panel from `web/x_accounts.json` (handles only when confirmed; otherwise "Handle not confirmed").
- **Ministry tab** for ministers/CM (portfolios, replies, threads per portfolio).
- **Evidence tab**: every claim row opens its source; research completeness list.
Compare a new profile against Bicholim (`#/rep/3`) tab by tab; any heading that exists there and not on the new profile must be either added or listed under completeness with a reason.

## After EVERY constituency: go through the overall pages and update them (mandatory last step, do it every time)
Open each of these and fix every number, list, chart, map layer and sentence that should now include the new constituency, then rebuild and re-check in the browser:
- **Home**: blurb counts (full profiles / affidavit-and-news profiles), tiles, glance, Council of Ministers cards (profile chip + photo), explorer list.
- **Explore** map and list; **Representatives** table (party, photo, links, columns).
- **Legislature**: questions tabled totals, "who asked how much" table, charts, map layer.
- **Development** (tabs: Map, Works in the news, Assembly questions, Sourced projects): add the AC to the `names` map in `devNews` and to `devQuestions`' `own` list; the map and counts come from `map_data.py`.
- **Problems**: filters and counts come from `issues_timeline.json`; check the new constituency appears under the filter and its threads read correctly.
- **Opposition and Issues** pages / tabs: criticism threads, "still reported open" lists, credit/opposition balance.
- **Corporate** (global): counts and entries; **News**: headline index filter list and counts (years, constituency dropdown); **Evidence**: global completeness and claims counts; footer/nav links.
- Then: `?v=` bump, `pytest`, static export, browser check for stale text, `undefined`, overflow, Taleigao/Ponda, photo placeholders.



## Tiers (agreed with the editor)
- **Light tier (do first for every remaining constituency; gate: `GN_TIER=light python pipeline/check_constituency.py <ac>`)**: ECI 2022 affidavit (assets, income, liabilities, cases with types), result, party history, education, relatives only if public representatives, titles/counts of questions the MLA tabled (question text read, replies NOT), news headlines in >= 8 threads, a map item, overall pages updated, tests, commit. Registry check only if the affidavit declares a private firm (basic company search, no graph).
- **Full tier (later, most prominent MLAs first; gate with `GN_TIER=full`, the default)**: reply PDFs (`laq_queue.py`, `laq_gap.py` for the 1000-row cap, `laq_dept.py` for ministers' departments), registry graph with co-directors, full-name director searches, earlier affidavits (2017/2012), works split one thread per project.
- Always record which tier a constituency has reached in its completeness list ("Light tier: replies not read") so nothing is shown as more complete than it is.
- Ministers (AC 17, 19) table no questions: the gate does not require own questions for them.
- `laq_queue.py` retries downloads only 3 times (a bad file once stalled it for 30 minutes). Owner ids are not listed anywhere public: find the member's OwnerId by matching question titles/places; `archive/eassembly/owner_names.json` is not reliable.

## Light-tier procedure (the fast path used from Canacona onwards)
1. **Winner and parties**: `scratch/winners.json` (rank 1 and 2 per AC from the ECI detailed results) tells you the winner's party and name; match the portal card on party and name.
2. **ECI portal** (tab `seed`): open `https://affidavit.eci.gov.in/candidate-affidavit`; one script sets `electionType` and `election` = `13-AC-GENERAL-3-23`, `states`=`S05`, `phase`=`2`, `constId`=<AC> (1.8 s between each) and clicks submit via `setTimeout` (it navigates); then a second script lists the "View more" links, fetches each page and reads party/name (the second ` Name: ` in the text) and `input[id^=pdfUrl]` (value = the token). Independents are matched by name. Download with `python pipeline/dl_aff.py "<token>" <slug>_2022_a<id>.pdf`.
2b. If the PDF has a good text layer (check `get_text()` length) read it with pymupdf; if the text is scrambled, render pages with `python pipeline/aff_sheets.py <pdf> <slug>` and read the key pages (income p2, cases p3-4, movable, immovable, liabilities, profession/contracts, abstract) as images.
3. **JSON**: `pipeline/mk_aff.py` `mk(...)` writes `pipeline/data/<slug>_affidavit_2022.json` from a list of `(key,label,value,excerpt,page,who)` rows plus income, totals, lenders, education, case types. Always add the notes about any figure that disagrees between pages.
4. **Profile code**: add a `light_profile(...)` call to `pipeline/light_profiles.py` (party events from Wikipedia raw text saved to `archive/corp/wiki_<slug>.wikitext`; relatives only for public representatives, with sources; registry note/graph if a private firm is declared). `build_data.py` executes that file.
5. **Questions**: the owner id of each MLA's questions is in `pipeline/owners.json` (`{owner: [ac, name, area]}`); identify it by counting the constituency's place names in an owner's titles (`laq_all_summaries.json`), confirm from question text, then `LAQ_NOPDF=1 python pipeline/laq_queue.py <owner> <short>` (details only, no replies). Ministers/Speakers table none: add the AC to `MINISTERS` in `check_constituency.py` and set `questions_note`.
6. **News**: `python pipeline/bing_ac.py <ac> "<Constituency>" "<MLA name>"`, `python pipeline/harvest_wpyears.py <ac>`, `python pipeline/news_index.py`; list the headlines (de-duplicated), then add `T[<ac>] = [...]` threads to `pipeline/issue_timeline.py` (>= 8 threads, >= 4 `work`; each status/basis written from the headlines only; allegations marked as such). Check `MISSING:` lines and fix the fragments.
7. **Rebuild**: issue_timeline, map_data, laq_detail (if replies exist), build_data, ingest, export_static, pytest, `GN_TIER=light python pipeline/check_constituency.py <ac>`, browser check of all tabs, then commit and push.

## Company-registry research (do for every constituency; ZaubaCorp pages opened in the browser pane, never the MCA portal)
1. **Declared firms**: for every company/firm in the affidavit (shares, loans, annexures, spouse) open `https://www.zaubacorp.com/companysearchresults/<NAME-WITH-HYPHENS>` in a browser-pane tab (`navigate`, then `get_page_text`; or `fetch` from inside the page, same origin). Try the full legal name AND a shorter form; a search with 0 records is not proof (searches for Karapur, Meridian, Palmyra and Vedas returned 0 although all exist; they were found through directors' tables). Co-operatives and banks are not MCA companies: say so; listed companies held as investments are not expanded.
2. **Company page**: record status, ROC, incorporation date, directors (current and past, with dates). The page's "Other Directorships of <name>" tables list every other company of each director: use them (they save requests).
3. **Full-name director search** of the MLA: `https://www.zaubacorp.com/directorsearchresults/<FULL-NAME>` using the full name as in the affidavit; then the director page `/<NAME>-<DIN>`. Identity is by name and director number only; never imply it beyond that. If the editor confirms identity (e.g. several Goa state companies under one number), say "identified by the project's editor; no document confirms it". Do the same for the spouse only if a public representative.
4. **Go outward** (A and X are directors of a company: find X's other directorships, their directors, and so on) to depth 4-5, capped for readability; record every level in `registry_graph` (tree of `_co(...)` companies and `_pe(...)` people in `pipeline/build_data.py`; `kind="mla"` for the MLA by name, `kind="pub"` for a public representative by name).
5. **Graph**: ONE graph per MLA (declared interests + registry links). It starts collapsed with the MLA and declared items; tapping a name opens its sub-graph and a details panel (kind, dates, source). Never draw the full tree at once.
6. **Rate limits**: pace requests (>= 3 seconds apart, read a few pages at a time). If ZaubaCorp shows "Performing security verification" / HTTP 429: STOP, never bypass; tell the user to clear it in the pane tab and try again later. HTTP 500 on a director page: try the company pages instead; say what could not be read.
7. **Archive**: save a text extract (no emails, addresses or phone numbers) to `archive/corp/zauba_<name>.txt`, register it as a source (`src(...)` tier 3 Aggregator) and make a claim per result with "name match only; being listed is not a finding" in the note. Compare facts side by side (e.g. an LLP incorporated after the affidavit's "as at" date is not an omission) but never infer wrongdoing.
8. **Completeness line**: "Company registry check" is Researched only when every declared firm was searched; list what was not searched.
9. Already done: Benaulim (Viegas), Valpoi (Rane), Calangute (Lobo), Aldona (Ferreira), Maem (Shet: full-name search 0), Sanquelim (Sawant: six listings, identified by editor). Still to do with directors: Bicholim (Shetye: no exact-name match), and still unread: the company pages for Karapur Estates, Karapur Agro, the four Goa state corporations and Farmboss Agritech.

## Steps (reference)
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

## Generic affidavit-only route (used for Calangute, AC 8)
For a new constituency, write `pipeline/data/<name>_affidavit_2022.json` (rows with key, label, value, excerpt, page; totals; income; loan_lenders; shares; extra_entities for firms named only in annexures; cases_count and cases_text; finance_keys; loans_ref) and call `affidavit_generic(...)` in `pipeline/build_data.py`; then add party history, relatives (name only public representatives), the ECI result, `own_questions` (find the eAssembly OwnerId from a tabling text, then harvest it), `completeness`, and headline threads in `pipeline/issue_timeline.py`. Check every date in a thread's status text against its items before publishing.

## After every constituency (standing rule from the user)
1. Update every other page that mentions counts or lists of researched constituencies: Home (blurb, tiles, glance), Explore, Representatives, Legislature, Development, Issues, Corporate, News, Evidence (completeness), Representatives table, and any "N constituencies" wording. Prefer computed counts (`PROFILED`, `AFFO()`) over typed numbers.
2. Rebuild, re-ingest, re-export, run pytest, bump `?v=`, then check Home, Explore, Reps, Legislature, Development, Issues, Corporate, News and Evidence in the browser for stale text, `undefined`, overflow and Taleigao/Ponda.
3. Never show photo placeholders. If no verified photo exists, show nothing in that spot.

## News year balance (added after a user correction)
Plain Bing News queries return mostly the latest months, so the harvest skews to the current year. For every constituency (light and full tier):
1. After `bing_ac.py`, also run `python pipeline/gnews_ac.py <ac>` (public Google News RSS, quarter-by-quarter windows from Mar 2022; 5 s pacing; it stops on repeated HTTP 429, never bypass that) and `harvest_wpyears.py <ac>`, then `news_index.py`.
2. List the headlines by year (`web/newsfeed.json`, `items[].d`) and write the threads so that 2022, 2023, 2024, 2025 and 2026 are each represented: a thread should cite headlines from several years where the issue lasted, and no year should supply more than about a third of the cited headlines. Check the year counts of the cited fragments before finishing; if a year is thin, search that year specifically (`after:`/`before:` windows) rather than leaving it thin.
